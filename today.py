import datetime
from dateutil import relativedelta
import requests
import os
from lxml import etree
import time
import hashlib

# Load local environment variables from .env file if it exists
if os.path.exists('.env'):
    with open('.env') as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                k, v = line.strip().split('=', 1)
                os.environ[k.strip()] = v.strip()

# Fine-grained personal access token with All Repositories access:
# Account permissions: read:Followers, read:Watching
# Repository permissions: read:Commit statuses, read:Contents, read:Issues, read:Metadata, read:Pull Requests
try:
    token = os.environ['ACCESS_TOKEN'].strip()
    if not token:
        raise KeyError('ACCESS_TOKEN')
    HEADERS = {'authorization': 'token ' + token}
    USER_NAME = os.environ['USER_NAME'].strip()
except KeyError as e:
    raise SystemExit(f'Missing required environment variable: {e}. Set it in GitHub Secrets or a .env file.') from e

# TODO: set this to your own birth date to power the "uptime" stat
BIRTHDAY = datetime.datetime(2006, 12, 4)

QUERY_COUNT = {'user_getter': 0, 'follower_getter': 0, 'graph_repos_stars': 0, 'recursive_loc': 0, 'graph_commits': 0, 'loc_query': 0}


def daily_readme(birthday):
    """Returns the length of time since I was born, e.g. 'XX years, XX months, XX days'"""
    diff = relativedelta.relativedelta(datetime.datetime.today(), birthday)
    return '{} {}, {} {}, {} {}{}'.format(
        diff.years, 'year' + format_plural(diff.years),
        diff.months, 'month' + format_plural(diff.months),
        diff.days, 'day' + format_plural(diff.days),
        ' 🎂' if (diff.months == 0 and diff.days == 0) else '')


def format_plural(unit):
    return 's' if unit != 1 else ''


def post_graphql(func_name, query, variables, retries=6):
    """POST a GraphQL query, retrying transient GitHub and network failures."""
    delay = 2
    last_response = None
    for attempt in range(retries):
        try:
            response = requests.post(
                'https://api.github.com/graphql',
                json={'query': query, 'variables': variables},
                headers=HEADERS,
                timeout=90,
            )
        except requests.RequestException as exc:
            print(f'{func_name} network error ({exc.__class__.__name__}), retrying in {delay}s...')
            time.sleep(delay)
            delay = min(delay * 2, 60)
            continue
        last_response = response
        if response.status_code == 200:
            payload = response.json()
            errors = payload.get('errors') or []
            if payload.get('data') is None and errors:
                message = '; '.join(error.get('message', '') for error in errors)
                transient = any(word in message.lower() for word in ('something went wrong', 'timeout', 'loading', 'abuse'))
                if transient and attempt < retries - 1:
                    print(f'{func_name} GraphQL error, retrying in {delay}s: {message}')
                    time.sleep(delay)
                    delay = min(delay * 2, 60)
                    continue
            return response
        if response.status_code in (403, 429, 500, 502, 503, 504) and attempt < retries - 1:
            retry_after = response.headers.get('Retry-After')
            wait = int(retry_after) if retry_after and retry_after.isdigit() else delay
            print(f'{func_name} got HTTP {response.status_code}, retrying in {wait}s...')
            time.sleep(wait)
            delay = min(delay * 2, 60)
            continue
        break
    return last_response


def simple_request(func_name, query, variables):
    """Returns a request, or raises an Exception if the response does not succeed."""
    request = post_graphql(func_name, query, variables)
    if request is not None and request.status_code == 200:
        payload = request.json()
        if payload.get('data') is None and payload.get('errors'):
            raise Exception(f"{func_name} failed: {payload['errors']}")
        return request
    if request is not None and request.status_code == 401:
        raise Exception(f"{func_name} failed: 401 Unauthorized (invalid or expired ACCESS_TOKEN). Response: {request.text}")
    status = request.status_code if request is not None else 'no response'
    body = request.text if request is not None else 'network error'
    raise Exception(func_name, ' has failed with a', status, body, QUERY_COUNT)


def graph_commits(start_date, end_date):
    """Uses GitHub's GraphQL v4 API to return my total commit count"""
    query_count('graph_commits')
    query = '''
    query($start_date: DateTime!, $end_date: DateTime!, $login: String!) {
        user(login: $login) {
            contributionsCollection(from: $start_date, to: $end_date) {
                contributionCalendar {
                    totalContributions
                }
            }
        }
    }'''
    variables = {'start_date': start_date, 'end_date': end_date, 'login': USER_NAME}
    request = simple_request(graph_commits.__name__, query, variables)
    return int(request.json()['data']['user']['contributionsCollection']['contributionCalendar']['totalContributions'])


def graph_repos_stars(count_type, owner_affiliation, cursor=None, total_stars=0):
    """Uses GitHub's GraphQL v4 API to return my total repository or star count."""
    query_count('graph_repos_stars')
    query = '''
    query ($owner_affiliation: [RepositoryAffiliation], $login: String!, $cursor: String) {
        user(login: $login) {
            repositories(first: 100, after: $cursor, ownerAffiliations: $owner_affiliation) {
                totalCount
                edges {
                    node {
                        ... on Repository {
                            nameWithOwner
                            stargazerCount
                        }
                    }
                }
                pageInfo { endCursor hasNextPage }
            }
        }
    }'''
    variables = {'owner_affiliation': owner_affiliation, 'login': USER_NAME, 'cursor': cursor}
    request = simple_request(graph_repos_stars.__name__, query, variables)
    repositories = request.json()['data']['user']['repositories']
    if count_type == 'repos':
        return repositories['totalCount']
    if count_type == 'stars':
        total_stars += stars_counter(repositories['edges'])
        if repositories['pageInfo']['hasNextPage']:
            return graph_repos_stars(count_type, owner_affiliation, repositories['pageInfo']['endCursor'], total_stars)
        return total_stars


def recursive_loc(owner, repo_name, data, cache_comment, addition_total=0, deletion_total=0, my_commits=0, cursor=None):
    """Uses GitHub's GraphQL v4 API and cursor pagination to fetch 100 commits from a repository at a time"""
    query_count('recursive_loc')
    query = '''
    query ($repo_name: String!, $owner: String!, $cursor: String, $author_id: ID!) {
        repository(name: $repo_name, owner: $owner) {
            defaultBranchRef {
                target {
                    ... on Commit {
                        history(first: 100, after: $cursor, author: {id: $author_id}) {
                            totalCount
                            edges {
                                node { ... on Commit { committedDate } author { user { id } } deletions additions }
                            }
                            pageInfo { endCursor hasNextPage }
                        }
                    }
                }
            }
        }
    }'''
    variables = {'repo_name': repo_name, 'owner': owner, 'cursor': cursor, 'author_id': OWNER_ID['id']}
    request = post_graphql(f'recursive_loc({owner}/{repo_name})', query, variables)
    if request is not None and request.status_code == 200:
        payload = request.json()
        repository = (payload.get('data') or {}).get('repository')
        if payload.get('data') is None and payload.get('errors'):
            force_close_file(data, cache_comment)
            raise Exception(f'recursive_loc({owner}/{repo_name}) failed:', payload['errors'])
        ref = (repository or {}).get('defaultBranchRef')
        history = ((ref or {}).get('target') or {}).get('history')
        if history is not None:
            return loc_counter_one_repo(owner, repo_name, data, cache_comment, history, addition_total, deletion_total, my_commits)
        return 0
    force_close_file(data, cache_comment)
    status = request.status_code if request is not None else 'no response'
    body = request.text if request is not None else 'network error'
    if status == 403:
        raise Exception(f'Too many requests while counting {owner}/{repo_name}. Hit the GitHub anti-abuse limit.')
    raise Exception(f'recursive_loc({owner}/{repo_name}) has failed with a', status, body, QUERY_COUNT)


def loc_counter_one_repo(owner, repo_name, data, cache_comment, history, addition_total, deletion_total, my_commits):
    """Recursively call recursive_loc, only counting commits authored by me"""
    for node in history['edges']:
        commit = node.get('node') or {}
        author = (commit.get('author') or {}).get('user')
        if author == OWNER_ID:
            my_commits += 1
            addition_total += commit.get('additions') or 0
            deletion_total += commit.get('deletions') or 0
    if history['edges'] == [] or not history['pageInfo']['hasNextPage']:
        return addition_total, deletion_total, my_commits
    return recursive_loc(owner, repo_name, data, cache_comment, addition_total, deletion_total, my_commits, history['pageInfo']['endCursor'])


def loc_query(owner_affiliation, comment_size=0, force_cache=False, cursor=None, edges=None):
    """Uses GitHub's GraphQL v4 API to query all repositories and return the total lines of code"""
    query_count('loc_query')
    query = '''
    query ($owner_affiliation: [RepositoryAffiliation], $login: String!, $cursor: String, $author_id: ID!) {
        user(login: $login) {
            repositories(first: 60, after: $cursor, ownerAffiliations: $owner_affiliation) {
                edges {
                    node {
                        ... on Repository {
                            nameWithOwner
                            defaultBranchRef { target { ... on Commit { history(author: {id: $author_id}) { totalCount } } } }
                        }
                    }
                }
                pageInfo { endCursor hasNextPage }
            }
        }
    }'''
    if edges is None:
        edges = []
    variables = {'owner_affiliation': owner_affiliation, 'login': USER_NAME, 'cursor': cursor, 'author_id': OWNER_ID['id']}
    request = simple_request(loc_query.__name__, query, variables)
    if request.json()['data']['user']['repositories']['pageInfo']['hasNextPage']:
        edges += request.json()['data']['user']['repositories']['edges']
        return loc_query(owner_affiliation, comment_size, force_cache, request.json()['data']['user']['repositories']['pageInfo']['endCursor'], edges)
    else:
        return cache_builder(edges + request.json()['data']['user']['repositories']['edges'], comment_size, force_cache)


def repo_commit_count(edge):
    """Return how many commits I authored on the repository's default branch."""
    try:
        ref = edge['node']['defaultBranchRef']
        if ref is None or ref.get('target') is None or ref['target'].get('history') is None:
            return 0
        return int(ref['target']['history']['totalCount'])
    except (TypeError, KeyError, AttributeError):
        return 0


def cache_builder(edges, comment_size, force_cache, loc_add=0, loc_del=0):
    """Checks each repository to see if it has been updated since the last time it was cached"""
    edges = [edge for edge in edges if (edge.get('node') or {}).get('nameWithOwner')]
    cached = True
    filename = 'cache/' + hashlib.sha256(USER_NAME.encode('utf-8')).hexdigest() + '.txt'
    try:
        with open(filename, 'r') as f:
            data = f.readlines()
    except FileNotFoundError:
        data = []
        if comment_size > 0:
            for _ in range(comment_size):
                data.append('This line is a comment block. Write whatever you want here.\n')
        with open(filename, 'w') as f:
            f.writelines(data)

    if len(data) - comment_size != len(edges) or force_cache:
        cached = False

    cache_comment = data[:comment_size]
    cached_lines = data[comment_size:]
    cache_by_hash = {}
    for line in cached_lines:
        parts = line.split()
        if len(parts) >= 5:
            cache_by_hash[parts[0]] = parts

    # Match cache rows by repository hash so a new repo does not wipe every other row.
    data = []
    for edge in edges:
        repo_hash = hashlib.sha256(edge['node']['nameWithOwner'].encode('utf-8')).hexdigest()
        parts = None if force_cache else cache_by_hash.get(repo_hash)
        if parts is None:
            data.append(repo_hash + ' 0 0 0 0\n')
        else:
            data.append(' '.join(parts[:5]) + '\n')

    for index in range(len(edges)):
        name = edges[index]['node']['nameWithOwner']
        repo_hash, commit_count, *__ = data[index].split()
        total_count = repo_commit_count(edges[index])
        if int(commit_count) == total_count:
            continue
        owner, repo_name = name.split('/')
        print(f'Counting lines in {name}...')
        try:
            loc = recursive_loc(owner, repo_name, data, cache_comment)
        except Exception as exc:
            if '401' in str(exc) or 'Unauthorized' in str(exc):
                raise
            print(f'Warning: skipped {name}: {exc}')
            continue
        if not loc:
            data[index] = repo_hash + ' 0 0 0 0\n'
        else:
            data[index] = repo_hash + ' ' + str(total_count) + ' ' + str(loc[2]) + ' ' + str(loc[0]) + ' ' + str(loc[1]) + '\n'
        with open(filename, 'w') as f:
            f.writelines(cache_comment)
            f.writelines(data)
    with open(filename, 'w') as f:
        f.writelines(cache_comment)
        f.writelines(data)
    for line in data:
        loc = line.split()
        loc_add += int(loc[3])
        loc_del += int(loc[4])
    return [loc_add, loc_del, loc_add - loc_del, cached]


def force_close_file(data, cache_comment):
    """Forces the cache file to close, preserving whatever data was written to it, in case of a crash."""
    filename = 'cache/' + hashlib.sha256(USER_NAME.encode('utf-8')).hexdigest() + '.txt'
    with open(filename, 'w') as f:
        f.writelines(cache_comment)
        f.writelines(data)
    print('There was an error while writing to the cache file. The file,', filename, 'has had the partial data saved and closed.')


def stars_counter(data):
    """Count total stars in repositories owned by me"""
    total_stars = 0
    for node in data:
        repo = node.get('node') or {}
        total_stars += repo.get('stargazerCount') or 0
    return total_stars


def svg_overwrite(filename, age_data, commit_data, star_data, repo_data, contrib_data, follower_data, loc_data):
    """Parse SVG files and update elements with age, commits, stars, repositories, and lines written"""
    tree = etree.parse(filename)
    root = tree.getroot()
    justify_format(root, 'uptime_data', age_data, 23)
    justify_format(root, 'commit_data', commit_data, 22)
    justify_format(root, 'star_data', star_data, 14)
    justify_format(root, 'repo_data', repo_data, 6)
    justify_format(root, 'contrib_data', contrib_data)
    justify_format(root, 'follower_data', follower_data, 10)
    justify_format(root, 'loc_data', loc_data[2], 9)
    justify_format(root, 'loc_add', loc_data[0])
    justify_format(root, 'loc_del', loc_data[1], 7)
    tree.write(filename, encoding='utf-8', xml_declaration=True)


def justify_format(root, element_id, new_text, length=0):
    """Updates the text of the element and adjusts the dots on the SVG for justification"""
    if isinstance(new_text, int):
        new_text = f"{'{:,}'.format(new_text)}"
    new_text = str(new_text)
    find_and_replace(root, element_id, new_text)
    just_len = max(0, length - len(new_text))
    if just_len <= 2:
        dot_map = {0: '', 1: ' ', 2: '. '}
        dot_string = dot_map[just_len]
    else:
        dot_string = ' ' + ('.' * just_len) + ' '
    find_and_replace(root, f"{element_id}_dots", dot_string)


def find_and_replace(root, element_id, new_text):
    """Finds the element in the SVG file and replaces its text with a new value"""
    element = root.find(f".//*[@id='{element_id}']")
    if element is not None:
        element.text = new_text


def commit_counter(comment_size):
    """Counts up my total commits, using the cache file created by cache_builder."""
    total_commits = 0
    filename = 'cache/' + hashlib.sha256(USER_NAME.encode('utf-8')).hexdigest() + '.txt'
    with open(filename, 'r') as f:
        data = f.readlines()
    data = data[comment_size:]
    for line in data:
        total_commits += int(line.split()[2])
    return total_commits


def user_getter(username):
    """Returns the account ID and creation time of the user"""
    query_count('user_getter')
    query = '''
    query($login: String!){
        user(login: $login) {
            id
            createdAt
        }
    }'''
    variables = {'login': username}
    request = simple_request(user_getter.__name__, query, variables)
    return {'id': request.json()['data']['user']['id']}, request.json()['data']['user']['createdAt']


def follower_getter(username):
    """Returns the number of followers of the user"""
    query_count('follower_getter')
    query = '''
    query($login: String!){
        user(login: $login) {
            followers { totalCount }
        }
    }'''
    request = simple_request(follower_getter.__name__, query, {'login': username})
    return int(request.json()['data']['user']['followers']['totalCount'])


def query_count(funct_id):
    """Counts how many times the GitHub GraphQL API is called"""
    global QUERY_COUNT
    QUERY_COUNT[funct_id] += 1


def perf_counter(funct, *args):
    """Calculates the time it takes for a function to run"""
    start = time.perf_counter()
    funct_return = funct(*args)
    return funct_return, time.perf_counter() - start


def formatter(query_type, difference, funct_return=False, whitespace=0):
    """Prints a formatted time differential"""
    print('{:<23}'.format(' ' + query_type + ':'), sep='', end='')
    print('{:>12}'.format('%.4f' % difference + ' s ')) if difference > 1 else print('{:>12}'.format('%.4f' % (difference * 1000) + ' ms'))
    if whitespace:
        return f"{'{:,}'.format(funct_return): <{whitespace}}"
    return funct_return


if __name__ == '__main__':
    """
    Parth Tomar (couder-04)
    Based on the profile-stats generator originally by Andrew Grant (Andrew6rant), 2022-2025
    """
    print('Calculation times:')

    user_data, user_time = perf_counter(user_getter, USER_NAME)
    OWNER_ID, acc_date = user_data
    formatter('account data', user_time)

    age_data, age_time = perf_counter(daily_readme, BIRTHDAY)
    formatter('age calculation', age_time)

    total_loc, loc_time = perf_counter(loc_query, ['OWNER', 'COLLABORATOR', 'ORGANIZATION_MEMBER'], 7)
    formatter('LOC (cached)', loc_time) if total_loc[-1] else formatter('LOC (no cache)', loc_time)

    commit_data, commit_time = perf_counter(commit_counter, 7)
    star_data, star_time = perf_counter(graph_repos_stars, 'stars', ['OWNER'])
    repo_data, repo_time = perf_counter(graph_repos_stars, 'repos', ['OWNER'])
    contrib_data, contrib_time = perf_counter(graph_repos_stars, 'repos', ['OWNER', 'COLLABORATOR', 'ORGANIZATION_MEMBER'])
    follower_data, follower_time = perf_counter(follower_getter, USER_NAME)

    for index in range(len(total_loc) - 1):
        total_loc[index] = '{:,}'.format(total_loc[index])

    svg_overwrite('dark_mode.svg', age_data, commit_data, star_data, repo_data, contrib_data, follower_data, total_loc[:-1])
    svg_overwrite('light_mode.svg', age_data, commit_data, star_data, repo_data, contrib_data, follower_data, total_loc[:-1])

    print('\033[F\033[F\033[F\033[F\033[F\033[F\033[F\033[F',
          '{:<21}'.format('Total function time:'), '{:>11}'.format('%.4f' % (user_time + age_time + loc_time + commit_time + star_time + repo_time + contrib_time + follower_time)),
          ' s \033[E\033[E\033[E\033[E\033[E\033[E\033[E\033[E', sep='')
    print('Total GitHub GraphQL API calls:', '{:>3}'.format(sum(QUERY_COUNT.values())))
    for funct_name, count in QUERY_COUNT.items():
        print('{:<28}'.format(' ' + funct_name + ':'), '{:>6}'.format(count))

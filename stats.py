"""Collect public GitHub data using the authenticated GitHub CLI."""
from collections import Counter
import json
import subprocess

LOGIN = 'qbhx224'

def query(body, **variables):
    args = ['gh', 'api', 'graphql', '-f', 'query=' + body]
    for name, value in variables.items():
        args.extend(['-f', f'{name}={value}'])
    return json.loads(subprocess.check_output(args))['data']

def collect():
    data = query("""
    query($login:String!, $search:String!) {
      search(type:ISSUE,query:$search){issueCount}
      user(login:$login){
        id followers{totalCount} following{totalCount}
        repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}
        contributionsCollection {
          contributionCalendar {totalContributions weeks{contributionDays{date contributionCount}}}
          commitContributionsByRepository(maxRepositories:100){repository{isPrivate}}
        }
      }
    }""", login=LOGIN, search='is:public is:pr author:'+LOGIN)
    user = data['user']
    activity = user['contributionsCollection']
    result = dict(repos=user['repositories']['totalCount'], followers=user['followers']['totalCount'],
                  following=user['following']['totalCount'], prs=data['search']['issueCount'],
                  contributed=sum(not x['repository']['isPrivate'] for x in activity['commitContributionsByRepository']),
                  calendar=activity['contributionCalendar'], stars=0, commits=0, additions=0, deletions=0)
    languages = Counter()
    cursor = {}
    while True:
        page = query("""
        query($login:String!, $id:ID!, $after:String){
          user(login:$login){
            repositories(first:20,after:$after,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false){
              pageInfo{hasNextPage endCursor}
              nodes{
                name stargazerCount
                languages(first:100,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}
                defaultBranchRef{target{...on Commit{
                  history(first:50,author:{id:$id}){nodes{additions deletions} pageInfo{hasNextPage endCursor}}
                }}}
              }
            }
          }
        }""", login=LOGIN, id=user['id'], **cursor)['user']['repositories']
        for repo in page['nodes']:
            result['stars'] += repo['stargazerCount']
            for edge in repo['languages']['edges']:
                languages[edge['node']['name']] += edge['size']
            if not repo['defaultBranchRef']:
                continue
            history = repo['defaultBranchRef']['target']['history']
            while True:
                for commit in history['nodes']:
                    result['commits'] += 1
                    for key in ('additions', 'deletions'):
                        result[key] += commit[key]
                if not history['pageInfo']['hasNextPage']:
                    break
                history = query("""
                query($login:String!, $name:String!, $id:ID!, $after:String!){
                  repository(owner:$login,name:$name){defaultBranchRef{target{...on Commit{
                    history(first:50,after:$after,author:{id:$id}){nodes{additions deletions} pageInfo{hasNextPage endCursor}}
                  }}}}
                }""",login=LOGIN,name=repo['name'],id=user['id'],
                    after=history['pageInfo']['endCursor'])['repository']['defaultBranchRef']['target']['history']
        if not page['pageInfo']['hasNextPage']:
            break
        cursor['after'] = page['pageInfo']['endCursor']
    result['languages'] = dict(languages.most_common())
    return result

if __name__ == '__main__':
    print(json.dumps(collect()))

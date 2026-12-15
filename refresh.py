"""Refresh selected PRs using the signed-in GitHub CLI."""
import argparse
import datetime, json, pathlib, subprocess
root = pathlib.Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=pathlib.Path, default=root / '_site' / 'index.html')
output = parser.parse_args().output
scope = json.loads((root/'scope.json').read_text())
fields = """state title url isDraft baseRefName headRefName reviewDecision
commits(last:1){nodes{commit{statusCheckRollup{state contexts(first:100){nodes{
...on CheckRun{name conclusion detailsUrl}
...on StatusContext{context state targetUrl}
}}}}}}"""
rows, queries = [], []
for group, items in enumerate(scope['groups']):
    for item in items:
        owner, repo = item.split('/')
        repo, num = repo.split('#')
        queries.append('p%d:repository(owner:%s,name:%s){isPrivate pullRequest(number:%d){%s}}' %
                       (len(rows), json.dumps(owner), json.dumps(repo), int(num), fields))
        rows.append(dict(group=group, ref=item))
response = json.loads(subprocess.check_output(['gh','api','graphql','-f','query={'+' '.join(queries)+'}']))['data']
for n,row in enumerate(rows):
    repository = response['p'+str(n)]
    if not repository or repository['isPrivate'] or not repository['pullRequest']:
        raise SystemExit(f"Public pull request unavailable: {row['ref']}")
    pr = repository['pullRequest']
    checks = pr.pop('commits')['nodes'][0]['commit']['statusCheckRollup'] or {}
    jobs = checks.get('contexts',{}).get('nodes',[])
    row.update(pr, ci=checks.get('state','NONE'),
               failures=[(j.get('name') or j.get('context'), j.get('detailsUrl') or j.get('targetUrl')) for j in jobs
                         if (j.get('conclusion') or j.get('state')) in ('FAILURE','ERROR','TIMED_OUT','ACTION_REQUIRED')],
               cancelled=sum(j.get('conclusion')=='CANCELLED' for j in jobs))
stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%d %b %Y · %H:%M UTC')
payload = json.dumps(dict(rows=rows, stamp=stamp, links=scope['links'])).replace('<',r'\u003c')
page = (root/'template.html').read_text().replace('/*DATA*/',payload)
output.parent.mkdir(parents=True, exist_ok=True)
temp = output.with_suffix('.new')
temp.write_text(page, encoding='utf-8')
temp.replace(output)
print(stamp, len(rows), 'PRs')

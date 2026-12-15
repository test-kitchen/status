# Test Kitchen status

[View the dashboard](https://test-kitchen.github.io/status/).

GitHub Actions regenerates the dashboard at minute 17 of every hour and on
pushes to main. To refresh on demand, open **Actions → Publish TK status →
Run workflow** and select main.

Update `scope.json` to add or remove tracked public pull requests. Update
`template.html` when the epic notes need revising. Only the generated
HTML is deployed to Pages.

For a local preview, sign in with `gh auth login`, run `python3 refresh.py`,
and open `_site/index.html`.

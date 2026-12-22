import app,json
app.init()
open('weekly-rules.json','w').write(json.dumps(app.kv('rules',app.defaults),indent=2))
print('Saved weekly-rules.json. Commit and push this file to change the GitHub Actions digest.')

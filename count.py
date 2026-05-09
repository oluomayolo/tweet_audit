import json

with open('tweets.js', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('window.YTD.tweets.part0 = ', '', 1)
tweets = json.loads(content)
print(f'Total tweets: {len(tweets)}')

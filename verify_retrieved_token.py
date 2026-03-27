import requests

token = "EAAW4uaZB5pmkBRLvt1zQajjDY5pr1swBzJ8IdfDG7fdJfeEBofZAebOyrbhsu5k6A6wF2Bzz2enMCNZCfsohPZCY2ZBsc0JBesn9SKr2Q2EDRVRkkMLAoOqC1AZBRyGI6EzaCWYZAuQJmQyp7zwAnoGZBJdqw8aM3Nq8sTEaIPFqB0aFws8tiss2m5vPiaWQZBQN79NLFiYOsxpKyQYo5hWLhp0WxVZCBUtrD0yogZD"

# 1. Check Me
me_url = f"https://graph.facebook.com/v19.0/me?access_token={token}"
res = requests.get(me_url)
print(f"ME_DATA: {res.text}")

# 2. Check Conversations (The real test)
conv_url = f"https://graph.facebook.com/v19.0/me/conversations?access_token={token}&limit=1"
res_conv = requests.get(conv_url)
print(f"CONV_DATA: {res_conv.text}")

import requests
from bs4 import BeautifulSoup
# import time
def translator(text,target='ja'):
    url = "https://translate.googleapis.com/translate_a/single"
    params = {
        "client": "gtx",
        "sl": "auto",
        "tl": target,
        "dt": "t",
        "q": text,
    }
    res=requests.get(url,params=params)
    return res.json()[0][0][0]
def card_data(tag: str,target='ja'):
    url = f"https://asia.nikkei.com/business/{tag}"  
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    
    try:
        response = requests.get(url=url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        image_tags = soup.find_all('img', class_='StreamArticleCard_streamArticleCardImage__H3eJ7')
        img_links = [img.get('src') for img in image_tags]
        
        cardTags = soup.find_all('h5', class_='StreamArticleCard_streamArticleCardTag__y2LDu')
        card_tag_text = [card_tag.text for card_tag in cardTags]
        
        cardHeadLine = soup.find_all('h4', class_='StreamArticleCard_streamArticleCardHeadline__ukq5Q')
        cardHeadLineText = [line.text for line in cardHeadLine]
        
        cardSubhead = soup.find_all('p', class_='StreamArticleCard_streamArticleCardSubhead__izQvq')
        cardSubheadText = [subhead.text for subhead in cardSubhead]
        
        timeStamp = soup.find_all('div', class_='StreamArticleCard_streamArticleCardDate__ztuOU')
        timeStamptext = [time.text for time in timeStamp]
        if target=='ja':
            card_tag_text=[translator(item,target)  for item in card_tag_text]
            cardHeadLineText=[translator(item,target)  for item in cardHeadLineText]
            cardSubheadText=[translator(item,target)  for item in cardSubheadText]
        


        
        return img_links, card_tag_text, cardHeadLineText, cardSubheadText, timeStamptext
    

    except requests.exceptions.RequestException as e:
        print(f"Request error for tag '{tag}': {e}")
        raise ValueError(f"Failed to fetch data for tag: {tag}") from e
    except Exception as e:  
        print(f"Parsing error for tag '{tag}': {e}")
        raise ValueError(f"Failed to parse data for tag: {tag}") from e

        

from src.scraping.apify_client import ApifyScraper
from src.scraping.image_scraper import ImageScraper

raw_urls = [
"https://www.instagram.com/p/DgKaCsBDnXq/?cnvx=Zjg5aWpiZmY2eHU=",
"https://www.instagram.com/p/Dds9hhoOwrX/?hvrq=aTVnMXU4bHI4OXoz",
"https://www.instagram.com/p/DgNpD8LRmEi/?evlk=dmx1dzVnMWVqZTIy",
"https://www.instagram.com/p/DeQtzg7DMjf/?fqnt=MWx6ODNnczYweDRjdQ==",
"https://www.instagram.com/p/DhPQHP5odJT/?hvrq=enB3eTRyc3QxNjg3",
"https://www.instagram.com/p/DfPRFXAjeAp/?fqnt=cTJoejE1NzVocWFw",
"https://www.instagram.com/p/DhI2IDFo2qJ/?hvrq=MXRreG54b2hzM2JsaA==",
"https://www.instagram.com/p/Df-ecNVKc1A/?jplx=MXF1ZDBvYXZyNHhyNw==",
"https://www.instagram.com/p/DgM6yccxT69/?knvt=ZWlvZnp5dnZrZGI1",
"https://www.instagram.com/p/DgR-ZKXoZU7/?knvt=MWVtNm1yemFhZjRlaQ==",
]

apify = ApifyScraper()
scraper = ImageScraper(apify)
df = scraper.fetch_from_urls(raw_urls)

print(f"\nDone! Total images saved: {len(df)}")

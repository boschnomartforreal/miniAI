from googlesearch import search
import sys

def test_search():
    try:
        results = list(search("python programming", num_results=3, advanced=True))
        for r in results:
            print("TITLE:", r.title)
            print("URL:", r.url)
            print("DESC:", r.description)
            print("---")
    except Exception as e:
        print("ERROR:", e)

if __name__ == "__main__":
    test_search()

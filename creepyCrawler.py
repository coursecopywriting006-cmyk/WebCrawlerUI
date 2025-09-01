#!/usr/bin/env python3

import ast
import json
import random
import re
import requests
import sys
import threading
import time
from bs4 import BeautifulSoup, Comment
try:
    from .fireprox import fire
except ImportError:
    try:
        from fireprox import fire
    except ImportError:
        fire = None
from queue import Queue
from requests.packages import urllib3
import argparse

class CreepyCrawler():
    def __init__(self, **kwargs):
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        self.email = kwargs.get('email', None)
        self.headers = kwargs.get('headers', None)
        self.cookies = kwargs.get('cookies', None)
        self.proxy = kwargs.get('proxy', None)
        self.fireprox = kwargs.get('fireprox', None)
        self.robots = kwargs.get('robots', None)
        self.sitemap = kwargs.get('sitemap', None)
        self.threads = kwargs.get('threads', 10)
        self.limit = kwargs.get('limit', 500)
        self.suppress_progress = kwargs.get('suppress_progress', True)
        self.files = []
        self.comments = kwargs.get('comments', False)
        self.tags = kwargs.get('tags', False)
        self.ips = kwargs.get('ips', False)
        self.headless = kwargs.get('headless', False)
        self.js = kwargs.get('js', False)
        self.tags_list = []
        self.comments_list = []
        self.emails = []
        self.ips_list = []
        self.social_links = []
        self.cloud_storage_list = []
        self.sub_domains = []
        self.interesting = []
        self.json_endpoints = []
        self.login_pages = []
        self.processed = []
        self.alerts = []
        self.js_list = []
        
        self.cloud_storage_regexes = [
            r"([A-z0-9-]*\.s3\.amazonaws\.com)",
            r"[^\.](s3\.amazonaws\.com\/[A-z0-9-]*)\/",
            r"([A-z0-9-]*\.blob\.core\.windows\.net\/[A-z0-9-]*)",
            r"[^\.](storage\.googleapis\.com\/[A-z0-9-]*)\/",
            r"([A-z0-9-]*\.storage\.googleapis\.com)"
        ]
        
        self.socials = ["youtube.com", "facebook.com", "instagram.com", "linkedin.com", "twitter.com", "x.com", "github.com"]
        self.socials_ignore = [
            "linkedin.com/feed", "facebook.com/terms.php", "facebook.com/privacy/explanation",
            "linkedin.com/sharing/share-offsite/", "help.github.com", "linkedin.com/redir",
            "facebook.com/dialog", "linkedin.com/feed/hashtag", "linkedin.com/cws",
            "twitter.com/hashtag", "x.com/hashtag", "facebook.com/sharer", "twitter.com/intent",
            "twitter.com/home?status=", "x.com/intent", "x.com/home?status=", "facebook.com/sharer.php",
            "facebook.com/share.php", "linkedin.com/shareArticle", "youtube.com/ads",
            "youtube.com/about", "youtube.com/creators", "youtube.com/howyoutubeworks",
            "google.com/youtube", "twitter.com/share", "twitter.com/privacy", "x.com/share",
            "x.com/privacy", "linkedin.com/static", "linkedin.com/learning", "help.instagram.com",
            "facebook.com/policy.php", "facebook.com/help", "facebook.com/about",
            "facebook.com/ads", "developers.facebook.com"
        ]
        
        self.file_extensions = [".pdf", ".docx", ".doc", ".xlsx", ".xls", ".pptx", ".ppt", ".exe", ".zip", ".7z", ".7zip", "pkg", "deb"]
        self.media_files_ignore = [".png", ".gif", ".jpg"]
        self.file_content_types = ["application/pdf"]
        self.interesting_content_types = []
        self.cf_strings = ["Checking if the site connection is secure", "Attention Required!", "Just a moment..."]
        self.tag_filters = [
            r"\b(UA-[\d-]{3,})",
            r"\b(AW-[\d-]{3,})",
            r"\b(G-(?=.{6,})(?:\d+[a-zA-Z]|[a-zA-Z]+\d)[a-zA-Z\d-]+)",
            r"\b(GTM-[\w]{3,})"
        ]
        
        self.fp_requests = []
        self.fp_urls = {}
        self.queue = Queue()
        self.done = threading.Event()
        
        self.__dict__.update(kwargs)
        
        if not hasattr(self, 'url') or not self.url:
            raise ValueError("URL is required")
            
        self.base_domain = ".".join(self.url.split("/")[-1].split(".")[-2:])
        self.email_domains = self.email or self.base_domain
        self.email_domains = self.email_domains.split(",")
        
        if self.headers:
            if isinstance(self.headers, str):
                self.headers = ast.literal_eval(self.headers)
        else:
            self.headers = {'user-agent': 'Screaming Frog SEO Spider/6.2'}
            
        if self.cookies:
            if isinstance(self.cookies, str):
                self.cookies = ast.literal_eval(self.cookies)
        else:
            self.cookies = {}
            
        if self.proxy:
            self.proxy = {"http": self.proxy, "https": self.proxy}
            
        if "https://" not in self.url and "http://" not in self.url:
            self.url = f"http://{self.url}"

    def precheck_url(self, url):
        base_url = url.split("?")[0].split("#")[0]
        
        if url.endswith("email-protection"):
            return
        if "mailto" in url:
            return
        if any(base_url.endswith(extension) for extension in self.media_files_ignore):
            return
            
        if re.findall(fr"[^A-z-]({'|'.join(self.socials)})/", base_url) and not any(ignore in base_url for ignore in self.socials_ignore):
            if url.count("/") < 3:
                return
            self.social_links.append(url.split("#")[0])
            return
            
        if any(base_url.endswith(extension) for extension in self.file_extensions):
            self.files.append(url.split("#")[0])
            return
            
        return True

    def postcheck_url(self, url):
        url_domain = url.replace("https://", "").replace("http://", "").split("/")[0]
        
        if url_domain.endswith(self.base_domain):
            if url_domain is not self.base_domain and url_domain not in self.sub_domains:
                self.sub_domains.append(url_domain)
            if url not in self.processed and url not in self.queue.queue:
                return True
        return

    def url_from_link(self, link, current_url):
        base_url = "/".join(current_url.split("/")[0:3])
        protocol = base_url.split("/")[0]
        
        if "@" in link:
            return
            
        if link.startswith("../"):
            count = link.count("../")
            link = f'{"/".join(current_url.split("/")[:-1*count])}/{link.replace("../","")}'
        elif link.startswith("//"):
            link = link.replace("//", "")
        elif link.startswith("/"):
            link = f"{base_url}{link}"
            
        if "//" in link and not link.startswith("http"):
            return
        if ":" in link and not link.startswith("http"):
            return
            
        if "http://" not in link and "https://" not in link:
            if "." not in link.split("/")[0]:
                link = f"{base_url}/{link}"
            else:
                link = f"{base_url}/{link}"
                
        return link

    def precheck_response(self, response):
        if response.status_code == 500:
            return
        if response.status_code == 429:
            if not self.alerts:
                self.alerts.append("Server responded with 429 'Too Many Requests'. Wait a bit and back off threads.")
            return
        elif response.status_code == 403:
            if response.headers.get("CF-RAY") and any(cf_string in response.text for cf_string in self.cf_strings):
                if not self.alerts:
                    self.alerts.append("Cloudflare challenge detected.")
                return
        return True

    def crawler(self):
        while True:
            url = self.queue.get()
            
            if url is None:
                self.queue.task_done()
                continue
                
            if self.alerts:
                self.queue.task_done()
                continue
                
            if self.limit != 0 and len(self.processed) > self.limit:
                self.alerts.append("Stopped when the link processing limit was reached")
                self.queue.task_done()
                continue
                
            try:
                if not self.suppress_progress:
                    print("Crawling {}".format(url.replace("%2F", "/")))
                    
                self.processed.append(url)
                
                response = requests.get(
                    url, 
                    headers=self.headers, 
                    cookies=self.cookies, 
                    proxies=self.proxy, 
                    verify=False, 
                    stream=True, 
                    timeout=10, 
                    allow_redirects=False
                )
                
                if not self.precheck_response(response):
                    self.queue.task_done()
                    response.close()
                    continue
                    
                if response.is_redirect:
                    next_url = response.headers.get('location', '')
                    if self.postcheck_url(next_url):
                        self.queue.put(next_url)
                    self.queue.task_done()
                    response.close()
                    continue
                    
                current_url = response.url
                
                if response.headers.get("Content-Security-Policy") and "frame-ancestors" in response.headers.get("Content-Security-Policy").lower():
                    self.interesting.append(response.headers.get("Content-Security-Policy"))
                    sub_matches = re.findall(rf'[A-z-]+\.{self.base_domain}', response.headers.get("Content-Security-Policy"))
                    if sub_matches:
                        self.sub_domains.extend(sub_matches)
                        
                if response.headers.get("content-type") and "text/html" not in response.headers.get("content-type"):
                    if any(response.url.endswith(extension) for extension in self.file_extensions):
                        self.files.append(current_url.split("#")[0])
                    elif any(response.headers.get("content-type") == content_type for content_type in self.file_content_types):
                        self.files.append(current_url.split("#")[0])
                    elif any(response.headers.get("content-type") == content_type for content_type in self.interesting_content_types):
                        self.interesting.append(current_url)
                    elif response.headers.get("content-type") == "application/json":
                        self.json_endpoints.append(current_url)
                    self.queue.task_done()
                    response.close()
                    continue
                    
                if not self.precheck_url(current_url):
                    self.queue.task_done()
                    response.close()
                    continue
                    
                response_text = response.text
                response.close()
                
                soup = BeautifulSoup(response_text, "html.parser")
                
                if self.js:
                    script_srcs = [script for script in soup.select("script") if script.get("src")]
                    for script in script_srcs:
                        if script.get("src").startswith("/"):
                            base_url = "/".join(current_url.split("/")[0:3])
                            self.js_list.append(base_url + script.get("src"))
                        elif current_url.split("/")[2] in script.get("src"):
                            self.js_list.append(script.get("src"))
                            
                if soup.select('[type="password"]'):
                    self.login_pages.append(current_url)
                    
                for cloud_storage_regex in self.cloud_storage_regexes:
                    self.cloud_storage_list.extend(re.findall(rf'{cloud_storage_regex}', response_text))
                    
                if self.ips:
                    self.ips_list.extend(re.findall(r'[^0-9-a-zA-Z]((?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[0-9]{1,2})\.(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[0-9]{1,2})\.(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[0-9]{1,2})\.(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[0-9]{1,2}))[^0-9-a-zA-Z]', response_text))
                    
                for email_domain in self.email_domains:
                    self.emails.extend([email.lower() for email in re.findall(fr"((?<!\\)[A-Za-z0-9+.]+@[\w]*{email_domain})", response_text)])
                    
                if self.comments:
                    self.comments_list.extend([comment.strip() for comment in soup.find_all(string=lambda text: isinstance(text, Comment))])
                    
                if self.tags:
                    for filter in self.tag_filters:
                        self.tags_list.extend([tag.strip().lower() for tag in re.findall(filter, response_text)])
                        
                hrefs = list(set([a["href"] for a in soup.find_all("a", href=True)]))
                
                if not hrefs:
                    if "Incapsula incident ID" in response_text:
                        if not self.alerts:
                            self.alerts.append(f"Incapsula challenge detected.")
                    self.queue.task_done()
                    continue
                    
                for href in hrefs:
                    href = self.url_from_link(href, current_url)
                    if href and self.precheck_url(href):
                        href = href.split("#")[0].split("?")[0].lower().strip()
                        if href and self.postcheck_url(href):
                            self.queue.put(href)
                            
            except requests.exceptions.TooManyRedirects:
                pass
            except requests.exceptions.Timeout:
                pass
            except requests.exceptions.ConnectionError:
                pass
            except Exception as e:
                if not self.suppress_progress:
                    print(f"Error processing {url}: {str(e)}")
                    
            self.queue.task_done()

    def run(self):
        self.queue.put(self.url)
        
        # Start worker threads
        for i in range(self.threads):
            t = threading.Thread(target=self.crawler, daemon=True)
            t.start()
            
        self.queue.join()
        self.done.set()
        
        # Remove duplicates and sort results
        self.social_links = sorted(list(set(self.social_links)))
        self.sub_domains = sorted(list(set(self.sub_domains)))
        self.emails = sorted(list(set(self.emails)))
        self.files = sorted(list(set(self.files)))
        self.login_pages = sorted(list(set(self.login_pages)))
        self.interesting = sorted(list(set(self.interesting)))
        self.cloud_storage_list = sorted(list(set(self.cloud_storage_list)))
        self.js_list = sorted(list(set(self.js_list)))
        
        return {
            "social_links": self.social_links,
            "sub_domains": self.sub_domains,
            "emails": self.emails,
            "files": self.files,
            "login_pages": self.login_pages,
            "interesting": self.interesting,
            "cloud_storage_list": self.cloud_storage_list,
            "js_list": self.js_list,
            "processed": self.processed,
            "alerts": self.alerts
        }

def main():
    parser = argparse.ArgumentParser(description="Crawl a site and extract useful recon info.")
    parser.add_argument("--url", required=True, help="An initial URL to target.")
    parser.add_argument("--email", help="A comma-separated list of email domains to look for. Defaults to the root domain of the passed-in URL.")
    parser.add_argument("--threads", type=int, default=10, help="The max number of threads to use. Defaults to 10.")
    parser.add_argument("--limit", type=int, default=500, help="The number of URLs to process before exiting. Defaults to 500. Set to 0 for no limit (careful).")
    parser.add_argument("--proxy", help="Specify a proxy to use.")
    parser.add_argument("--headers", help="Override defaults with the indicated headers. ex: \"{'user-agent':'value','accept':'value'}\"")
    parser.add_argument("--cookies", help="Provide cookies to use in requests. Useful for auth. ex: \"{'Authorization':'value','blah':'value'}\"")
    parser.add_argument("--json", action="store_true", help="Output in JSON format")
    parser.add_argument("--robots", action="store_true", help="Search pages found in the robots.txt file")
    parser.add_argument("--sitemap", action="store_true", help="Search pages found in the site's sitemap")
    parser.add_argument("--suppress_progress", action="store_true", help="Only show final output")
    parser.add_argument("--comments", action="store_true", help="Return HTML comments extracted from crawled pages")
    parser.add_argument("--tags", action="store_true", help="Return tags (UA,GTM,etc.) extracted from crawled pages")
    parser.add_argument("--ips", action="store_true", help="Return IP addresses extracted from crawled page content")
    parser.add_argument("--js", action="store_true", help="Return a list of local JS sources from crawled content")
    
    args = parser.parse_args()
    
    try:
        crawler = CreepyCrawler(**vars(args))
        results = crawler.run()
        
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            # Pretty print results
            print(f"\n=== Results for {args.url} ===")
            print(f"Social Links ({len(results['social_links'])}): {results['social_links']}")
            print(f"Subdomains ({len(results['sub_domains'])}): {results['sub_domains']}")
            print(f"Emails ({len(results['emails'])}): {results['emails']}")
            print(f"Files ({len(results['files'])}): {results['files']}")
            print(f"Login Pages ({len(results['login_pages'])}): {results['login_pages']}")
            print(f"Interesting ({len(results['interesting'])}): {results['interesting']}")
            print(f"Cloud Storage ({len(results['cloud_storage_list'])}): {results['cloud_storage_list']}")
            if results['js_list']:
                print(f"JS Sources ({len(results['js_list'])}): {results['js_list']}")
                
    except Exception as e:
        if args.json:
            print(json.dumps({"error": str(e)}))
        else:
            print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()

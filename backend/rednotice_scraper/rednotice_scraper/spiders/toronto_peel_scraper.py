import csv
import time
import httpx
from selectolax.parser import HTMLParser


class TorontoPeelPoliceScraper:
    def get_profiles(self):
        """
        Extract records.
        """
        profile_links = set()
        for i in range(1, 5):
            url = f'https://www.tps.ca/organizational-chart/specialized-operations-command/detective-operations/investigative-services/homicide/most-wanted/?page={i}'
            response = httpx.get(url)
            html = HTMLParser(response.text)

            # Base case
            current_page_number = html.css_first('div.pagination li.active').text()
            if int(current_page_number) != i:
                break

            # Extract fugitive profile links
            links = html.css('article.suspect a')
            for link in links:
                profile_links.add(link.attributes['href'])

        return profile_links

    def extract_profile_data(self):
        """
        Extract data from records.
        """
        profile_links = toronto_fugitive_profiles_list()
        link = list(profile_links)
        url = f'https://www.tps.ca{link[2]}'
        print(url)
        response = httpx.get(url)
        html = HTMLParser(response.text)

        # Extract
        name = html.css_first('div.people-content h1').text()
        print(name)
        info_block = html.css('div.meta p')

        charge = info_block[0].text().strip()
        print(charge)

        profile_content = html.css('div.people-content p')
        # print(profile_content)
        print(profile_content[3].text().strip())
        print(profile_content[4].text().strip())
        # print(profile_content[2].text().strip())
        print('\n')

        for link in profile_links:
            url = f'https://www.tps.ca{link}'
            print(url)
            response = httpx.get(url)
            html = HTMLParser(response.text)

            # Extract
            name = html.css_first('div.people-content h1').text()
            print(name)
            info_block = html.css('div.meta p')

            charge = info_block[0].text().strip()
            print(charge)

            profile_content = html.css('div.people-content p')
            # print(profile_content)
            print(profile_content[3].text().strip())
            # print(profile_content[3].text().strip())
            # print(profile_content[2].text().strip())
            print('\n')
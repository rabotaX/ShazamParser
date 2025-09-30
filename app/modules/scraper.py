
import logging
import cloudscraper
from bs4 import BeautifulSoup

from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class ShazamScraper:
    shazam_url: str = "https://www.shazam.com"

    def __init__(self):
        self._client = cloudscraper.create_scraper()

    
    def _get_content(
        self,
        url: str,
    ) -> Dict[str, Any] | None:
        try:
            response = self._client.get(
                url=url,
                headers={
                    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 YaBrowser/25.8.0.0 Safari/537.36",
                }
            )
        except:
            return

        if response.status_code != 200:
            return
        
        return {
            "url": url,
            "content": response.text,
        }
    

    def _get_music_from_page(
        self,
        content: BeautifulSoup,
    ) -> List[Any]:
        """
        Метод для получения музыки с страницы...

        Параметры:
        - content: BeautifulSoup - преобразнованный контент страницы...

        Вывод
        - list[dict]
        """
        
        result = []
        soup = BeautifulSoup(content, "lxml")

        items = soup.find_all(name="div", attrs={
            "data-test-id": "songItem"
        })

        if not items: 
            return result

        for item in items:
            item_link = item.find(name="a", attrs={
                "data-test-id": "charts_userevent_list_songTitle"
            })

            if not item_link:
                continue

            item_artist = item.find(name="a", attrs={
                "data-test-id": "charts_userevent_list_artistName",
            })

            if not item_artist:
                continue

            music_title = item_link.text
            music_url = self.shazam_url + item_link.get("href", "")

            artist_title = item_artist.text
            artist_url = self.shazam_url + item_artist.get("href", "")

            result.append({
                "music": music_title,
                "music_url": music_url,
                "artist": artist_title,
                "artist_url": artist_url
            })

        return result
    

    def _get_items(
        self,
        url: str
    ) -> Dict[str, Any] | None:
        """
        Метод для получения списка музыки...

        Параметры:
        - url: str - ссылка на страницу с музыкой

        Вывод:
        - dict {items, count}
        """
        
        content = self._get_content(url=url)
        
        result = {
            "items": [],
            "count": 0
        }

        if not content:
            return result
        
        content = content.get("content")
        result["items"] = self._get_music_from_page(content=content)
        result["count"] = len(result["items"])

        return result


    def get_charts(
        self,
        country: str = "world",
        city: str = "",
    ) -> Dict[str, Any] | None:
        """
        Метод получения музыки с раздела чартов (топов)...

        Параметры:
        - country: str - страна
        - city: str - город (необязателен)

        Вывод:
        - dict {items, count}
        """

        result = {}
        try:
            section = "top-200"
            if city: section = "top-50"

            url = "/".join([self.shazam_url, "charts", section, country, city]).replace(" ", "")
            result = self._get_items(url=url)
            
            logger.info(msg=f"Получение информации раздела TOP прошло успешно! ({country=}, {city=})")
        except Exception as ex:
            logger.error(msg=f"Получение информации раздела TOP закончилась ошибкой ({country=}, {city=}, {ex=})")

        return result


    def get_discovery(
        self,
        country: str,
    ) -> Dict[str, Any] | None:
        """
        Метод получения музыки с раздела дискавери...

        Параметры:
        - country: str - страна

        Вывод:
        - dict {items, count}
        """
        
        result = {}

        try:
            url = "/".join([self.shazam_url, "charts", "discovery", country]).replace(" ", "")
            result = self._get_items(url=url)
            
            logger.info(msg=f"Получение информации раздела DISCOVERY прошло успешно! ({country=})")
        except Exception as ex:
            logger.error(msg=f"Получение информации раздела DISCOVERY закончилось ошибкой! ({country=}, {ex=})")
            
        return result
    

    def get_genres(
        self,
        country: str = "world",
        genres: str = "dance",
    ) -> Dict[str, Any] | None:
        """
        Метод получения музыки с раздела жанров...

        Параметры:
        - country: str - страна
        - genres: str - жанр

        Вывод:
        - dict {items, count}
        """
        
        result = {}
        
        try:
            url = "/".join([self.shazam_url, "charts", "genre", country, genres]).replace(" ", "")
            result = self._get_items(url=url)
            
            logger.info(msg=f"Получение информации раздела GENRES прошло успешно! ({country=}, {genres=})")
        except Exception as ex:
            logger.error(msg=f"Получение информации раздела GENRES закончилось ошибкой! ({country=}, {genres=}, {ex=})")
        
        return result


    def __get_options(
        self,
        content: str,
        key: str
    ) -> List[Any]:
        result = []
        soup = BeautifulSoup(content, "lxml")

        select = soup.find(name="select", attrs={
            "aria-label": key
        })

        if not select:
            return result
        
        options = select.find_all("option")

        for item in options:
            result.append((item.text, item.get("value")))

        return result


    def _get_countries_option(
        self,
        content: str
    ) -> List[Any]:
        return self.__get_options(content=content, key="Search Country")
    

    def _get_cities_option(
        self,
        content: str
    ) -> List[Any]:
        return self.__get_options(content=content, key="Cities")
        
    
    def _get_genres_option(
        self,
        content: str
    ) -> List[Any]:
        return self.__get_options(content=content, key="Genres")
    
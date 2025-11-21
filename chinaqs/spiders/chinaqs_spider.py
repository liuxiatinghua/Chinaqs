import scrapy
import  json
from chinaqs.items import ChinaqsItem


class ChinaqsSpiderSpider(scrapy.Spider):
    name = "chinaqs_spider"
    allowed_domains = ["qschina.cn"]
    start_urls = [
        "https://www.qschina.cn/sites/default/files/qs-rankings-data/cn/2ef80177bf0f59cffb6ebea7e5cc43a8.txt?_=1763294488474"
    ]

    def start_requests(self):
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": "https://www.qschina.cn/university-rankings/world-university-rankings/2026",
            "Cookie": "_ga=GA1.1.1560485687.1763294489; _ga_29KNGNK9HC=GS2.1.s1763294149$o1$g1$t1763294488$j60$l0$h0; _ga_HLKFSN9Q00=GS2.1.s1763289093$o2$g1$t1763294488$j60$l0$h0; _gat_gtag_UA_37767707_8=1; _gid=GA1.2.1272406732.1763294489; _hjSession_173635=eyJpZCI6IjdkNjQ5MWJkLTg2YTctNGFkMC1hMmQxLWZiYjQ5Mjc4OGJkOCIsImMiOjE3NjMyODkxMTIwMzUsInMiOjAsInIiOjAsInNiIjowLCJzciI6MCwic2UiOjAsImZzIjowLCJzcCI6MH0=; _hjSessionUser_173635=eyJpZCI6IjFhMmQ4NWMxLWIwZjItNTFmMi05YmFjLWZjOGQ0N2NhMTNhZCIsImNyZWF0ZWQiOjE3NjMyNzIxNzMzMDYsImV4aXN0aW5nIjp0cnVlfQ==; acw_tc=ac11000117632941484524489e064425a9549cf0865c8a4451bdf95a434ddc; cookie-agreed=2; cookie-agreed-categories=[%22necessary%22%2C%22analytics%22]; cookie-agreed-version=1.0.0; Hm_lpvt_e479a6c6846597fcef51b3d40cfae443=1763294489; Hm_lvt_e479a6c6846597fcef51b3d40cfae443=1763272133,1763290485,1763294148"
        }
        for url in self.start_urls:
            yield scrapy.Request(url, headers=headers, callback=self.parse)

    def parse(self, response, **kwargs):
        try:
            raw_text = response.text.strip()
            if raw_text.startswith("data:"):
                raw_text = raw_text[len("data:"):].strip()

            # 解析顶层JSON
            top_level_dict = json.loads(raw_text)
            data_list = top_level_dict.get("data", [])
            self.logger.info(f"成功提取{len(data_list)}条学校数据，开始解析...")

            for item_data in data_list:
                if not isinstance(item_data, dict):
                    self.logger.warning(f"跳过非字典数据：{item_data}")
                    continue

                item = ChinaqsItem()

                # 1. 学校排名
                item["rank"] = item_data.get("rank_display", "").strip() or None

                # 2. 学校名称
                title_html = item_data.get("title", "")
                if title_html:
                    name = scrapy.Selector(text=title_html).xpath('//a[@class="uni-link"]/text()').get()
                    item["name"] = name.strip() if name else None
                else:
                    item["name"] = None
                # 3. 国家
                item["country"] = item_data.get("country", "").strip() or None
                # 4. 综合评分
                item["overall_score"] = item_data.get("score", "").strip() or None

                # 5. 详细分数
                # 国际学生占比（ind_0）
                item["international_students_ratio"] = self._extract_score(item_data.get("ind_0", ""))
                # 国际研究网络（ind_1）
                item["international_research_network"] = self._extract_score(item_data.get("ind_1", ""))
                # 国际教师比例（ind_2）
                item["international_faculty_ratio"] = self._extract_score(item_data.get("ind_2", ""))

                if item["name"] and item["rank"]:
                    yield item

        except json.JSONDecodeError:
            self.logger.error("JSON解析失败！原始响应：\n" + response.text[:500])
        except Exception as e:
            self.logger.error(f"解析出错：{str(e)}")

    def _extract_score(self, html):
        if not html:
            return None
        score = scrapy.Selector(text=html).xpath('//div[@class="td-wrap"]/text()').get()
        return score.strip() if score else None
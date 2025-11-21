# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class ChinaqsItem(scrapy.Item):
    # define the fields for your item here like:
    # name = scrapy.Field()
    rank = scrapy.Field()  # 排名（rank_display）
    name = scrapy.Field()  # 学校名称（title中的a标签文本）
    country = scrapy.Field()  # 国家（country）
    overall_score = scrapy.Field()  # 综合评分（score）
    # 详细分数（对应具体指标名称）
    international_students_ratio = scrapy.Field()  # 国际学生占比（ind_0）
    international_research_network = scrapy.Field()  # 国际研究网络（ind_1）
    international_faculty_ratio = scrapy.Field()  # 国际教师比例（ind_2）


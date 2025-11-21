# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import pymysql
from scrapy.exceptions import DropItem


class ChinaqsPipeline:
    def __init__(self, host, port, user, password, db):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.db = db
        self.conn = None
        self.cursor = None

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            host=crawler.settings.get('MYSQL_HOST'),
            port=crawler.settings.get('MYSQL_PORT'),
            user=crawler.settings.get('MYSQL_USER'),
            password=crawler.settings.get('MYSQL_PASSWORD'),
            db=crawler.settings.get('MYSQL_DB')
        )

    def open_spider(self, spider):
        try:
            self.conn = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                db=self.db,
                charset='utf8mb4'  # 支持中文
            )
            self.cursor = self.conn.cursor()
            spider.logger.info("MySQL连接成功！")
        except Exception as e:
            spider.logger.error(f"MySQL连接失败：{str(e)}")
            raise  # 连接失败则终止爬虫


    def process_item(self, item, spider):
        try:
            sql = """
            INSERT INTO university_rankings (
            `rank`, name, country, overall_score,
            international_students_ratio, international_research_network,
            international_faculty_ratio
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            values = (
                item.get('rank'),
                item.get('name'),
                item.get('country'),
                item.get('overall_score'),
                item.get('international_students_ratio'),
                item.get('international_research_network'),
                item.get('international_faculty_ratio')
            )

            self.cursor.execute(sql, values)
            self.conn.commit()
            spider.logger.info(f"成功插入数据：{item['name']}")
            return item
        except Exception as e:
            self.conn.rollback()
            spider.logger.error(f"插入数据失败：{str(e)}，数据：{item}")
            raise DropItem(f"插入数据失败：{str(e)}")

    def close_spider(self, spider):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        spider.logger.info("MySQL连接已关闭")

import math
import json
from collections import Counter
from datetime import datetime

class KnowledgeMemory:
    """
    知识记忆模块 - 支持多源数据整合 + TF-IDF 向量检索
    
    功能：
    - 从不同来源添加知识（工具执行结果、用户行为、手动配置等）
    - 基于 TF-IDF 的向量化检索
    - 持久化存储为 JSON 文件
    """
    
    def __init__(self):
        """初始化知识库"""
        self.items = []       # 存储所有知识条目
        self.idf = {}         # 逆文档频率
        self.total_docs = 0   # 文档总数
    
    def add(self, text, source="user", metadata=None):
        """
        添加知识条目，支持多源数据标识
        
        参数:
            text: 知识内容文本
            source: 数据来源 (wiki/doc/behavior/config/tool/design/user)
            metadata: 附加元数据 (url, author, version 等)
        """
        # 去重：检查是否已存在相同内容
        for item in self.items:
            if item["text"] == text:
                if source not in item["source"]:
                    item["source"].append(source)
                if metadata:
                    item["metadata"].update(metadata)
                self._compute_idf()
                return
        
        # 新增知识条目
        self.items.append({
            "text": text,
            "source": [source] if isinstance(source, str) else source,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat()
        })
        self.total_docs = len(self.items)
        self._compute_idf()
    
    def _compute_idf(self):
        """计算 IDF（逆文档频率），用于 TF-IDF 向量化"""
        doc_freq = {}
        for item in self.items:
            words = set(self._tokenize(item["text"]))
            for w in words:
                doc_freq[w] = doc_freq.get(w, 0) + 1
        self.idf = {}
        for w, freq in doc_freq.items():
            self.idf[w] = math.log((self.total_docs + 1) / (freq + 1)) + 1
    
    def _tokenize(self, text):
        """简单分词：保留字母数字和空格"""
        return [ch for ch in text if ch.isalnum() or ch == ' ']
    
    def _compute_tfidf(self, text):
        """计算文本的 TF-IDF 向量"""
        tokens = self._tokenize(text)
        if not tokens:
            return {}
        tf = Counter(tokens)
        vec = {}
        for w, count in tf.items():
            vec[w] = (count / len(tokens)) * self.idf.get(w, 1.0)
        return vec
    
    def _cosine_similarity(self, vec1, vec2):
        """计算两个向量的余弦相似度"""
        if not vec1 or not vec2:
            return 0.0
        keys = set(vec1.keys()) | set(vec2.keys())
        dot = sum(vec1.get(k, 0) * vec2.get(k, 0) for k in keys)
        norm1 = math.sqrt(sum(v*v for v in vec1.values()))
        norm2 = math.sqrt(sum(v*v for v in vec2.values()))
        return dot / (norm1 * norm2) if norm1 and norm2 else 0.0
    
    def search(self, query, top_k=3, source_filter=None):
        """
        检索知识，支持按来源过滤
        
        参数:
            query: 查询文本
            top_k: 返回前 K 个结果
            source_filter: 过滤来源列表，如 ["wiki", "doc"]
        
        返回:
            按相似度排序的知识列表，每条包含 similarity, text, source, metadata
        """
        if not self.items:
            return []
        qvec = self._compute_tfidf(query)
        results = []
        for item in self.items:
            if source_filter and item["source"] != source_filter:
                continue
            ivec = self._compute_tfidf(item["text"])
            sim = self._cosine_similarity(qvec, ivec)
            results.append((sim, item))
        results.sort(reverse=True, key=lambda x: x[0])
        return [{
            "similarity": float(sim),
            "text": item["text"],
            "source": item["source"],
            "metadata": item["metadata"]
        } for sim, item in results[:top_k]]
    
    def save(self, path="knowledge_memory.json"):
        """保存知识库到 JSON 文件"""
        data = [{
            "text": item["text"],
            "source": item["source"],
            "metadata": item["metadata"],
            "created_at": item["created_at"]
        } for item in self.items]
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"知识库已保存到 {path}")
    
    def load(self, path="knowledge_memory.json"):
        """从 JSON 文件加载知识库"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            for item in data:
                self.items.append({
                    "text": item["text"],
                    "source": item["source"],
                    "metadata": item.get("metadata", {}),
                    "created_at": item.get("created_at", "")
                })
            self.total_docs = len(self.items)
            self._compute_idf()
            return True
        except FileNotFoundError:
            return False

# 测试代码
if __name__ == "__main__":
    km = KnowledgeMemory()
    km.add("麒麟操作系统是基于 Linux 内核的国产操作系统", source="wiki")
    km.add("OS Agent 需要记忆用户的操作偏好和习惯", source="doc")
    km.add("向量检索可以快速找到相似的知识条目", source="design")
    km.add("用户偏好：使用 vim 作为默认编辑器", source="behavior")
    
    print("测试搜索 '麒麟系统':")
    for r in km.search("麒麟系统"):
        print(f"  [{r['source'][0]}] {r['text']} (相似度: {r['similarity']:.3f})")
    
    km.save()

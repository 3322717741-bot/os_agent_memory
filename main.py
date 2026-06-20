"""
OS Agent 主框架 - 整合知识记忆和偏好记忆

功能：
- 统一入口：通过 OS_Agent 类调用所有功能
- 知识记忆：添加、搜索知识
- 偏好记忆：添加、查询偏好
- 数据持久化：一键保存所有数据
"""

from knowledge_memory import KnowledgeMemory
from preference_memory import PreferenceMemory

class OS_Agent:
    """
    OS Agent 主类
    
    使用示例:
        agent = OS_Agent()
        agent.add_knowledge("这是知识", source="wiki")
        agent.search_knowledge("查询")
        agent.add_preference("editor", "vim", scene="coding")
        agent.get_preferences()
        agent.save()
    """
    
    def __init__(self, user_id="default_user"):
        """
        初始化 OS Agent
        
        参数:
            user_id: 用户标识，用于偏好管理
        """
        self.user_id = user_id
        self.knowledge = KnowledgeMemory()
        self.preferences = PreferenceMemory()
        # 尝试加载已有数据
        self.knowledge.load()
        self.preferences.load()
        print(f"OS Agent 初始化完成，用户: {user_id}")
    
    def add_knowledge(self, text, source="user", metadata=None):
        """
        添加知识条目
        
        参数:
            text: 知识内容
            source: 数据来源 (wiki/doc/behavior/config/tool/design/user)
            metadata: 附加元数据
        """
        self.knowledge.add(text, source, metadata)
        print(f"知识已添加: {text[:30]}...")
    
    def search_knowledge(self, query, top_k=3, source_filter=None):
        """
        搜索知识
        
        参数:
            query: 查询文本
            top_k: 返回前 K 个结果
            source_filter: 过滤来源列表
        
        返回:
            相似度排序的知识列表
        """
        results = self.knowledge.search(query, top_k, source_filter)
        print(f"搜索 '{query}' 返回 {len(results)} 条结果:")
        for r in results:
            print(f"  [{r['source'][0]}] {r['text']} (相似度: {r['similarity']:.3f})")
        return results
    
    def add_preference(self, pref_type, value, scene=None, confidence=1.0):
        """
        添加或更新用户偏好（版本化）
        
        参数:
            pref_type: 偏好类型 (editor, theme, language, terminal...)
            value: 偏好值
            scene: 适用场景 (coding, writing, default...)
            confidence: 置信度 (0-1)
        """
        self.preferences.add(self.user_id, pref_type, value, scene, confidence)
        print(f"偏好已更新: {pref_type} = {value} (scene: {scene or 'default'})")
    
    def get_preferences(self, pref_type=None, scene=None):
        """
        查询当前用户的偏好
        
        参数:
            pref_type: 可选，按类型过滤
            scene: 可选，按场景过滤
        
        返回:
            偏好列表
        """
        results = self.preferences.get(self.user_id, pref_type, scene)
        print(f"用户 {self.user_id} 的偏好:")
        for p in results:
            old = f"，曾用值: {[v['value'] for v in p['old_versions']]}" if p.get('old_versions') else ""
            print(f"  {p['type']}: {p['value']} (v{p['version']}{old}, 置信度: {p['confidence']})")
        return results
    
    def save(self):
        """保存所有数据（知识库 + 偏好）到 JSON 文件"""
        self.knowledge.save()
        self.preferences.save()
        print("所有数据已保存")

# 测试代码
if __name__ == "__main__":
    # 创建 Agent 实例
    agent = OS_Agent(user_id="test_user")
    
    print("\n" + "="*50)
    print("1. 添加知识")
    print("="*50)
    agent.add_knowledge("麒麟操作系统是基于 Linux 内核的国产操作系统", "wiki")
    agent.add_knowledge("OS Agent 需要记忆用户的操作偏好和习惯", "doc")
    agent.add_knowledge("用户经常使用 git 进行版本管理", "behavior")
    
    print("\n" + "="*50)
    print("2. 搜索知识")
    print("="*50)
    agent.search_knowledge("麒麟")
    agent.search_knowledge("git")
    
    print("\n" + "="*50)
    print("3. 添加偏好（版本化）")
    print("="*50)
    agent.add_preference("editor", "vim", scene="coding", confidence=0.9)
    agent.add_preference("editor", "vscode", scene="coding", confidence=0.95)  # 版本升级
    
    print("\n" + "="*50)
    print("4. 查询偏好")
    print("="*50)
    agent.get_preferences()
    
    print("\n" + "="*50)
    print("5. 保存数据")
    print("="*50)
    agent.save()

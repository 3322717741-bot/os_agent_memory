import json
from datetime import datetime

class PreferenceMemory:
    """
    偏好记忆模块 - 版本化管理用户偏好
    
    功能：
    - 按用户、类型、场景存储偏好
    - 版本化管理：更新时保留历史记录
    - 置信度评估：记录偏好的可信度
    - 支持偏好回溯：可查看历史变更
    """
    
    def __init__(self):
        """初始化偏好记忆"""
        self.preferences = []
    
    def add(self, user_id, pref_type, value, scene=None, confidence=1.0):
        """
        添加或更新用户偏好（版本化）
        
        参数:
            user_id: 用户标识
            pref_type: 偏好类型 (如 editor, theme, language)
            value: 偏好值
            scene: 适用场景 (如 coding, writing, default)
            confidence: 置信度 (0-1)
        """
        # 查找是否已存在相同类型和场景的偏好
        for p in self.preferences:
            if p["user_id"] == user_id and p["type"] == pref_type and p["scene"] == scene:
                # 保存旧版本到历史记录
                p["old_versions"] = p.get("old_versions", []) + [{
                    "value": p["value"],
                    "updated_at": p["updated_at"]
                }]
                # 更新为新版本
                p["value"] = value
                p["confidence"] = confidence
                p["updated_at"] = datetime.now().isoformat()
                p["version"] = p.get("version", 0) + 1
                return
        
        # 新增偏好
        self.preferences.append({
            "user_id": user_id,
            "type": pref_type,
            "value": value,
            "scene": scene or "default",
            "confidence": confidence,
            "version": 1,
            "old_versions": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        })
    
    def get(self, user_id, pref_type=None, scene=None):
        """
        查询用户偏好，支持按类型和场景过滤
        
        参数:
            user_id: 用户标识
            pref_type: 可选，按类型过滤
            scene: 可选，按场景过滤
        
        返回:
            匹配的偏好列表
        """
        results = []
        for p in self.preferences:
            if p["user_id"] != user_id:
                continue
            if pref_type and p["type"] != pref_type:
                continue
            if scene and p["scene"] != scene:
                continue
            results.append(p)
        return results
    
    def save(self, path="preferences.json"):
        """保存偏好到 JSON 文件"""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self.preferences, f, ensure_ascii=False, indent=2)
        print(f"偏好已保存到 {path}")
    
    def load(self, path="preferences.json"):
        """从 JSON 文件加载偏好"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                self.preferences = json.load(f)
            return True
        except FileNotFoundError:
            return False

# 测试代码
if __name__ == "__main__":
    pm = PreferenceMemory()
    pm.add("user_001", "editor", "vim", scene="coding", confidence=0.9)
    pm.add("user_001", "editor", "vscode", scene="coding", confidence=0.95)
    pm.add("user_001", "theme", "dark", scene="coding", confidence=1.0)
    
    print("user_001 的所有偏好:")
    for p in pm.get("user_001"):
        old = f"，曾用值: {[v['value'] for v in p['old_versions']]}" if p['old_versions'] else ""
        print(f"  {p['type']}: {p['value']} (v{p['version']}{old})")
    
    pm.save()

# -*- coding: utf-8 -*-
"""测试隔离：单元测试只覆盖本地规则引擎（mock），强制禁用真实 AI，不发网络请求。

即使本机 .env 配置了真实 Key，测试也一律走 mock 分支，保证：
1. 测试不依赖外部接口、不消耗额度；
2. 断言的是规则引擎的稳定契约，而不是模型当次生成内容。
"""
import os

import ai_service

# 清掉环境变量与已加载的类属性，使 Config.has_real_ai() 返回 False
os.environ.pop("OPENAI_API_KEY", None)
ai_service.Config.OPENAI_API_KEY = ""

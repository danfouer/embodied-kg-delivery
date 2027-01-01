#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate graph.en.json from graph.json by translating node labels,
normalized labels and community names into English.

Design goals
------------
* Node ``id``, ``source_file`` and ``source_location`` are kept UNCHANGED so
  that provenance and ``query.py source`` still resolve to the Chinese corpus.
* The translation is a plain dictionary in this file -- contributors can add
  or fix translations via a pull request (see CONTRIBUTING.md).
* ``--check`` reports untranslated labels and exits non-zero, so CI can guard
  translation coverage whenever the corpus grows.

Usage
-----
    python scripts/translate_graph.py            # write graph.en.json
    python scripts/translate_graph.py --check    # verify coverage (CI mode)
"""

import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZH_PATH = os.path.join(BASE_DIR, "graph.json")
EN_PATH = os.path.join(BASE_DIR, "graph.en.json")

# ---------------------------------------------------------------------------
# Chinese -> English translation dictionary. Add / improve entries via PR.
# Keys are exact node labels or community names from graph.json.
# ---------------------------------------------------------------------------
LABEL_EN = {
    # ---- file-level page nodes ----
    "人工智能概论.md": "Introduction to Artificial Intelligence.md",
    "人工智能概论（精华）": "Introduction to Artificial Intelligence (Essentials)",
    "智能机器人与具身智能.md": "Intelligent Robots and Embodied AI.md",
    "智能机器人与具身智能（精华）": "Intelligent Robots and Embodied AI (Essentials)",
    "机器学习方法与应用.md": "Machine Learning Methods and Applications.md",
    "机器学习方法与应用（精华）": "Machine Learning Methods and Applications (Essentials)",
    "生成式人工智能.md": "Generative Artificial Intelligence.md",
    "生成式人工智能（精华）": "Generative Artificial Intelligence (Essentials)",
    "自主智能系统基础.md": "Foundations of Autonomous Intelligent Systems.md",
    "自主智能系统基础（精华）": "Foundations of Autonomous Intelligent Systems (Essentials)",
    "自动驾驶理论算法与实践.md": "Autonomous Driving: Theory, Algorithms and Practice.md",
    "自动驾驶理论、算法与实践（精华）": "Autonomous Driving: Theory, Algorithms and Practice (Essentials)",
    "面向具身智能的编程基础.md": "Programming Fundamentals for Embodied AI.md",
    "面向具身智能的编程基础（教学体系精华）": "Programming Fundamentals for Embodied AI (Teaching System Essentials)",
    "IVFC2026中国智能车未来挑战赛.md": "IVFC2026 China Intelligent Vehicle Future Challenge.md",
    "IVFC2026赛事知识映射.md": "IVFC2026 Competition Knowledge Mapping.md",
    "蚂蚁灵波具身大模型挑战赛.md": "Ant Lingbo Embodied Large Model Challenge.md",
    "蚂蚁灵波赛事知识映射.md": "Lingbo Competition Knowledge Mapping.md",
    "MECE能力体系总览.md": "MECE Competency Framework Overview.md",
    "MECE 能力体系总览": "MECE Competency Framework Overview",
    "新赛事扩展接口.md": "New Competition Extension Interface.md",
    "新赛事扩展接口": "New Competition Extension Interface",
    "重组原则与使用说明.md": "Reorganization Principles and Usage Guide.md",
    "具身智能赛事知识图谱 · 重组原则与使用说明": "Embodied-AI Competition Knowledge Graph - Reorganization Principles and Usage Guide",

    # ---- corpus-level section nodes ----
    "知识体系精华": "Knowledge System Essentials",
    "第一部分 智能机器人": "Part I: Intelligent Robots",
    "第二部分 具身智能": "Part II: Embodied AI",
    "核心方法论": "Core Methodology",
    "定位": "Positioning",
    "关键说明": "Key Notes",
    "映射总表": "Master Mapping Table",
    "双主线结构": "Dual-Mainline Structure",
    "核心架构：三阶火箭": "Core Architecture: The Three-Stage Rocket",
    "自驱引擎": "Self-Driven Engine",
    "覆盖率体检与前置缺口": "Coverage Checkup and Prerequisite Gaps",
    "三道硬约束": "Three Hard Constraints",
    "六个能力域（读 · 写 · 算 · 审 · 构 · 迁）": "Six Competency Domains (Read, Write, Compute, Audit, Build, Migrate)",
    "四能级阶梯（L1–L4）": "Four-Level Ladder (L1-L4)",
    "结构：能控 → 能观 → 综合": "Structure: Controllable -> Observable -> Synthesis",
    "能力图谱：六域四能级矩阵": "Competency Map: Six-Domain x Four-Level Matrix",
    "两册的域分工规律": "Domain Division Rule Across the Two Volumes",
    "上册《能控能观》：C 程序设计与数据结构": "Volume I 'Controllable & Observable': C Programming and Data Structures",
    "下册《故事新编》：从 TAOCP 到具身智能": "Volume II 'Stories Rewritten': From TAOCP to Embodied AI",
    "与六本教材的关系": "Relationship with the Six Textbooks",
    "与赛事的关联": "Links to Competitions",
    "教学方法：95 个 TAOCP 发明者故事": "Teaching Method: 95 TAOCP Inventor Stories",
    "20 个必做 TAOCP 复现清单": "20 Mandatory TAOCP Reproduction Tasks",
    "教学落地：两门课程设计的评分验证": "Teaching Delivery: Scoring Validation of Two Course Designs",
    "程序语言与数据结构课程设计（上册对应）": "Programming Language and Data Structures Course Design (Volume I)",
    "微处理器与控制器课程设计（下册 B 主线对应）": "Microprocessor and Controller Course Design (Volume II, Mainline B)",

    # ---- general principles / MECE ----
    "一、核心理念：先习而后学，赛事牵引": "I. Core Philosophy: Practice First, Learn Later, Competition-Driven",
    "一、MECE 划分原则": "I. MECE Partitioning Principles",
    "一、扩展原则": "I. Extension Principles",
    "一、赛事概况": "I. Competition Overview",
    "二、MECE 重组原则": "II. MECE Reorganization Principles",
    "二、能力域划分（MECE）": "II. Competency Domain Partition (MECE)",
    "二、扩展操作步骤": "II. Extension Procedure",
    "二、评测口径": "II. Evaluation Criteria",
    "二、赛事平台（CARLA 0.9.16）": "II. Competition Platform (CARLA 0.9.16)",
    "三、六本教材的定位": "III. Positioning of the Six Textbooks",
    "三、能力域之间的逻辑关系": "III. Logical Relationships Among Competency Domains",
    "三、扩展示例（假设新增「无人机自主导航挑战赛」）": "III. Extension Example (Assuming a New 'UAV Autonomous Navigation Challenge')",
    "三、提交要求": "III. Submission Requirements",
    "三、本地测试环境要求": "III. Local Test Environment Requirements",
    "四、与教材知识模块的对应": "IV. Correspondence with Textbook Knowledge Modules",
    "四、接口的可查询性": "IV. Queryability of the Interface",
    "四、模型与环境": "IV. Models and Environment",
    "四、知识图谱的构建与管理": "IV. Knowledge Graph Construction and Management",
    "四、算法接入接口": "IV. Algorithm Integration Interface",
    "五、学习路径建议": "V. Recommended Learning Path",
    "五、对参赛者的能力要求（赛事牵引的能力域）": "V. Competitor Requirements (Competition-Driven Domains)",
    "五、评分口径": "V. Scoring Criteria",
    "六、对参赛者的能力要求（赛事牵引的能力域）": "VI. Competitor Requirements (Competition-Driven Domains)",
    "按「先习而后学」的路径组织": "Organized by the 'Practice First, Learn Later' Path",
    "第一阶：先参赛（习）——直接动手": "Stage 1: Compete First (Practice) - Hands On",
    "第二阶：再补学（学）——按问题回溯知识": "Stage 2: Learn Later - Trace Back from Problems",
    "第三阶：验证迭代（验）": "Stage 3: Validate and Iterate",
    "第四阶：决赛跃迁（真机交付）": "Stage 4: Leap to the Finals (Real-Robot Delivery)",

    # ---- MECE competency domains ----
    "能力域 1：仿真环境与系统接入能力": "Domain 1: Simulation Environment and System Integration",
    "能力域 2：多传感器感知与融合能力": "Domain 2: Multi-Sensor Perception and Fusion",
    "能力域 3：定位与地图能力": "Domain 3: Localization and Mapping",
    "能力域 4：决策与任务规划能力": "Domain 4: Decision Making and Task Planning",
    "能力域 5：运动规划与控制能力": "Domain 5: Motion Planning and Control",
    "能力域 6：具身大模型与多模态能力": "Domain 6: Embodied Large Models and Multimodality",
    "能力域 7：策略学习与训练能力": "Domain 7: Policy Learning and Training",
    "能力域 8：仿真测试与验证能力": "Domain 8: Simulation Testing and Validation",
    "能力域 9：编程基础与系统交付能力": "Domain 9: Programming Fundamentals and System Delivery",
    "三、能力域之间的逻辑关系": "III. Logical Relationships Among Competency Domains",

    # ---- extension interface ----
    "步骤 1：登记赛事目标": "Step 1: Register Competition Objectives",
    "步骤 2：评估能力域": "Step 2: Assess Competency Domains",
    "步骤 3：建立知识映射": "Step 3: Build Knowledge Mapping",
    "步骤 4：补充知识模块（如需）": "Step 4: Add Knowledge Modules (if needed)",
    "步骤 5：重建图谱": "Step 5: Rebuild the Graph",

    # ---- competitions ----
    "IVFC2026 · 中国智能车未来挑战赛": "IVFC2026 - China Intelligent Vehicle Future Challenge",
    "IVFC2026 · 赛事—能力域—知识模块映射": "IVFC2026 - Competition-Competency-Knowledge Mapping",
    "蚂蚁灵波具身大模型挑战赛": "Ant Lingbo Embodied Large Model Challenge",
    "蚂蚁灵波具身大模型挑战赛 · 赛事—能力域—知识模块映射": "Ant Lingbo Embodied Large Model Challenge - Competition-Competency-Knowledge Mapping",
    "决赛阶段补充映射（2026-11-16 真机决赛）": "Final-Stage Supplemental Mapping (2026-11-16 Real-Robot Finals)",
    "6.1 决赛基本配置": "6.1 Finals Basic Setup",
    "6.2 决赛对能力域的具体要求": "6.2 Specific Competency Requirements for the Finals",
    "6.3 决赛各团队方案与成绩": "6.3 Team Solutions and Results in the Finals",
    "6.4 决赛核心教训（与第 6 章跨越鸿沟的呼应）": "6.4 Core Lessons from the Finals (Echoing Chapter 6: Crossing the Gap)",
    "六、决赛阶段（2026-11-16 决赛答辩实录）": "VI. Final Stage (2026-11-16 Finals Defense Record)",

    # ---- textbook chapter headings (generic) ----
    "第1章 绪论": "Chapter 1: Introduction",
    "三、六本教材的定位": "III. Positioning of the Six Textbooks",

    # Introduction to AI
    "第2章 知识表示": "Chapter 2: Knowledge Representation",
    "第3章 搜索求解": "Chapter 3: Search and Problem Solving",
    "第4章 博弈搜索": "Chapter 4: Adversarial Search",
    "第5章 确定性推理": "Chapter 5: Deterministic Reasoning",
    "第6章 不确定性推理": "Chapter 6: Reasoning under Uncertainty",
    "第7章 机器学习": "Chapter 7: Machine Learning",
    "第8章 概率图模型": "Chapter 8: Probabilistic Graphical Models",
    "第9章 大语言模型": "Chapter 9: Large Language Models",
    "第10章 神经网络": "Chapter 10: Neural Networks",
    "第10章 大模型": "Chapter 10: Large Models",
    "第11章 生成式人工智能的评估、安全与伦理": "Chapter 11: Evaluation, Safety and Ethics of Generative AI",

    # Machine Learning
    "第1章 机器学习基础": "Chapter 1: Foundations of Machine Learning",
    "第2章 非参数化模型": "Chapter 2: Nonparametric Models",
    "第3章 线性模型": "Chapter 3: Linear Models",
    "第4章 聚类方法": "Chapter 4: Clustering Methods",
    "第5章 决策树": "Chapter 5: Decision Trees",
    "第6章 EM 算法与隐变量模型": "Chapter 6: EM Algorithm and Latent Variable Models",
    "第7章 集成学习": "Chapter 7: Ensemble Learning",
    "第8章 神经网络与深度学习": "Chapter 8: Neural Networks and Deep Learning",
    "第13章 强化学习基础": "Chapter 13: Foundations of Reinforcement Learning",

    # Generative AI
    "第1章 生成式人工智能概述": "Chapter 1: Overview of Generative AI",
    "第2章 生成模型基础": "Chapter 2: Foundations of Generative Models",
    "第3章 Transformer": "Chapter 3: Transformer",
    "第4章 生成对抗网络（GAN）": "Chapter 4: Generative Adversarial Networks (GAN)",
    "第5章 自回归模型": "Chapter 5: Autoregressive Models",
    "第6章 流模型": "Chapter 6: Flow Models",
    "第7章 能量模型": "Chapter 7: Energy-Based Models",
    "第8章 扩散模型": "Chapter 8: Diffusion Models",
    "第9章 大语言模型": "Chapter 9: Large Language Models",
    "第10章 多模态生成及应用": "Chapter 10: Multimodal Generation and Applications",
    "第11章 生成式模型": "Chapter 11: Generative Models",

    # Autonomous Systems
    "第1章 自主智能系统概述": "Chapter 1: Overview of Autonomous Intelligent Systems",
    "第2章 自主智能系统反馈理论": "Chapter 2: Feedback Theory for Autonomous Systems",
    "第4章 自主决策系统": "Chapter 4: Autonomous Decision Systems",
    "第5章 智能控制系统": "Chapter 5: Intelligent Control Systems",
    "第13章 认知和神经科学启发的自动驾驶系统": "Chapter 13: Cognition- and Neuroscience-Inspired Autonomous Driving",
    "第14章 基于数据驱动的学习型自动驾驶系统": "Chapter 14: Data-Driven Learning-Based Autonomous Driving",

    # Autonomous Driving
    "第2章 自动驾驶的传感器系统": "Chapter 2: Sensor Systems for Autonomous Driving",
    "第3章 交通场景感知与理解": "Chapter 3: Traffic Scene Perception and Understanding",
    "第4章 弱势道路使用者（VRU）的行为识别与预测": "Chapter 4: Vulnerable Road User (VRU) Behavior Recognition and Prediction",
    "第5章 自动驾驶周围车辆行为预测与驾驶风格识别": "Chapter 5: Surrounding Vehicle Behavior Prediction and Driving Style Recognition",
    "第6章 自动驾驶的高精度地图": "Chapter 6: High-Definition Maps for Autonomous Driving",
    "第7章 自动驾驶的空间定位": "Chapter 7: Spatial Localization for Autonomous Driving",
    "第8章 自动驾驶的行为决策": "Chapter 8: Behavioral Decision Making for Autonomous Driving",
    "第9章 自动驾驶的运动规划": "Chapter 9: Motion Planning for Autonomous Driving",
    "第10章 自动驾驶的控制": "Chapter 10: Control for Autonomous Driving",
    "第11章 自动驾驶的仿真、测试与验证": "Chapter 11: Simulation, Testing and Validation for Autonomous Driving",
    "第12章 室内智能移动机器人": "Chapter 12: Indoor Intelligent Mobile Robots",

    # Robotics and Embodied AI
    "第1章 机器人构成": "Chapter 1: Robot Composition",
    "第2章 机器人学基础": "Chapter 2: Fundamentals of Robotics",
    "第3章 机器人感知与传感": "Chapter 3: Robot Perception and Sensing",
    "第4章 运动控制": "Chapter 4: Motion Control",
    "第5章 导航与路径规划": "Chapter 5: Navigation and Path Planning",
    "第6章 决策与任务规划": "Chapter 6: Decision Making and Task Planning",
    "第7章 具身智能概论": "Chapter 7: Introduction to Embodied AI",
    "第8章 具身多模态大模型": "Chapter 8: Embodied Multimodal Large Models",
    "第9章 具身交互学习": "Chapter 9: Embodied Interactive Learning",
    "第3章 环境感知系统": "Chapter 3: Environmental Perception Systems",

    # ---- dynamic material-tracking file & mapping supplements (daily collection) ----
    "教材建设动态素材追踪.md": "Textbook Development Material Tracker.md",
    "具身智能教材建设动态素材追踪": "Embodied-AI Textbook Development Material Tracker",
    "2026-11-18 采集（关键词 6 组）": "2026-11-18 Collection (6 Keyword Groups)",
    "一、具身智能新教材出版动态": "I. New Embodied-AI Textbook Publications",
    "二、重点专题：《具身智能机器人实践与应用》（清华社，2026-04）": "II. Featured: 'Embodied Intelligence Robot Practice and Applications' (Tsinghua UP, 2026-04)",
    "三、教材建设机制动态：智元启动具身智能教材体系建设": "III. Textbook Development Mechanism: AgiBot Launches Embodied-AI Textbook System",
    "四、核心教材补充信息：《智能机器人与具身智能》（张涛主编）": "IV. Core Textbook Update: 'Intelligent Robots and Embodied AI' (ed. Zhang Tao)",
    "五、英文参考：Building Embodied AI（第二版，2026）": "V. English Reference: Building Embodied AI (2nd ed., 2026)",
    "六、系统建模与仿真教材": "VI. Systems Modeling and Simulation Textbooks",
    "七、平行智能 / ACP 方法 / 数字孪生（学术资源，无新教材）": "VII. Parallel Intelligence / ACP / Digital Twin (Academic Resources, No New Textbooks)",
    "八、数字孪生课程设计案例（国际/国内）": "VIII. Digital Twin Course Design Cases (International / Domestic)",
    "九、人形机器人建模仿真平台生态（2025–2026 更新）": "IX. Humanoid Robot Modeling & Simulation Platform Ecosystem (2025-2026 Update)",
    "十、认知架构 / 具身认知课程资源（无新中文教材）": "X. Cognitive Architecture / Embodied Cognition Course Resources (No New Chinese Textbooks)",
    "2026-11-19 采集（关键词 6 组）": "2026-11-19 Collection (6 Keyword Groups)",
    "一、具身智能新教材（3 本昨日未收录）": "I. New Embodied-AI Textbooks (3 Not Previously Collected)",
    "二、系统建模与仿真新增教材": "II. New Systems Modeling and Simulation Textbooks",
    "三、平行智能 / ACP 方法（新增权威文献 + 教学辨析素材）": "III. Parallel Intelligence / ACP (New Authoritative Literature + Teaching Clarification Material)",
    "四、数字孪生教育课程设计案例（5 个，全部新增）": "IV. Digital Twin Education Course Design Cases (5, All New)",
    "五、人形机器人建模仿真平台生态（版本更新 + 横评）": "V. Humanoid Robot Modeling & Simulation Platform Ecosystem (Version Updates + Comparison)",
    "六、认知架构 / 具身认知（新增 1 本英文专著 + 3 门课程）": "VI. Cognitive Architecture / Embodied Cognition (1 New English Monograph + 3 Courses)",
    "2026-11-20 采集（关键词 6 组）": "2026-11-20 Collection (6 Keyword Groups)",
    "一、具身智能新教材（新增 8 本，昨日未收录）": "I. New Embodied-AI Textbooks (8 New, Not Previously Collected)",
    "二、系统建模与仿真新增教材（1 本）": "II. New Systems Modeling and Simulation Textbooks (1)",
    "三、平行智能 / ACP 方法（新增权威论文 + 落地案例，仍无新教材）": "III. Parallel Intelligence / ACP (New Authoritative Papers + Application Cases, Still No New Textbooks)",
    "四、数字孪生教育课程设计案例（2 个新增）": "IV. Digital Twin Education Course Design Cases (2 New)",
    "五、人形机器人建模仿真平台生态（方法论 + 数据基础设施更新）": "V. Humanoid Robot Modeling & Simulation Platform Ecosystem (Methodology + Data Infrastructure Updates)",
    "六、认知架构 / 具身认知（新增 1 本权威英文教材 + 2 门课程）": "VI. Cognitive Architecture / Embodied Cognition (1 New Authoritative English Textbook + 2 Courses)",
    "外部生态资源映射补充（2026-11-20 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-11-20 Collection)",
    "2026-11-21 采集（关键词 6 组）": "2026-11-21 Collection (6 Keyword Groups)",
    "一、具身智能新教材（1 本新增职教通识教材 + 1 条细节更新）": "I. New Embodied-AI Textbooks (1 New Vocational General-Education Textbook + 1 Detail Update)",
    "二、系统建模与仿真（新增 1 本教材 + 1 门国家级慕课）": "II. Systems Modeling and Simulation (1 New Textbook + 1 National MOOC)",
    "三、平行智能 / ACP 方法（新增 1 篇权威连接性论文）": "III. Parallel Intelligence / ACP (1 New Authoritative Bridging Paper)",
    "四、数字孪生教育课程设计案例（4 个新增，含 2 套完整课程大纲）": "IV. Digital Twin Education Course Design Cases (4 New, incl. 2 Complete Syllabi)",
    "五、人形机器人建模仿真平台生态（版本口径更新 + 选型方法论）": "V. Humanoid Robot Modeling & Simulation Platform Ecosystem (Version Baseline Updates + Selection Methodology)",
    "六、认知架构 / 具身认知（新增 2 本对标教材）": "VI. Cognitive Architecture / Embodied Cognition (2 New Reference Textbooks)",
    "外部生态资源映射补充（2026-11-21 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-11-21 Collection)",
    "2026-11-22 采集（关键词 6 组 + 补充 2 组）": "2026-11-22 Collection (6 Keyword Groups + 2 Supplementary Groups)",
    "一、具身智能新教材（新增 1 本 + 通识层补充）": "I. New Embodied-AI Textbooks (1 New + General-Education Supplements)",
    "二、系统建模与仿真（新增 1 本，第五种路线）": "II. Systems Modeling and Simulation (1 New, the Fifth Route)",
    "三、平行智能 / ACP 方法（新增 1 篇视觉迁移综述，仍无新教材）": "III. Parallel Intelligence / ACP (1 New Vision-Transfer Review, Still No New Textbooks)",
    "四、数字孪生教育课程设计案例（新增 1 个微专业 + 1 次开课更新）": "IV. Digital Twin Education Course Design Cases (1 New Micro-Major + 1 Course Offering Update)",
    "五、人形机器人建模仿真平台与课程（新增 3 门 2026 国际课程）": "V. Humanoid Robot Modeling & Simulation Platforms and Courses (3 New 2026 International Courses)",
    "六、认知架构 / 具身认知（新增 2 本中文教材 + 1 个方法论案例）": "VI. Cognitive Architecture / Embodied Cognition (2 New Chinese Textbooks + 1 Methodology Case)",
    "外部生态资源映射补充（2026-11-22 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-11-22 Collection)",
    "2026-11-24 采集（关键词 6 组）": "2026-11-24 Collection (6 Keyword Groups)",
    "一、具身智能新教材（新增 2 本，同一作者两种定位）": "I. New Embodied-AI Textbooks (2 New, Two Positions by the Same Author)",
    "二、系统建模与仿真（新增 2 本，经典译著 + 工具书新版）": "II. Systems Modeling and Simulation (2 New, a Classic Translation + an Updated Toolbook)",
    "三、平行智能 / ACP 方法（无新教材，新增 1 篇 2025 权威论文 + 理论体系梳理）": "III. Parallel Intelligence / ACP (No New Textbooks, 1 New 2025 Authoritative Paper + Theoretical Framework Review)",
    "四、数字孪生教育课程设计案例（新增 2 本教材 + 2 门在线课程）": "IV. Digital Twin Education Course Design Cases (2 New Textbooks + 2 Online Courses)",
    "五、人形机器人建模仿真平台（双仿真交叉验证方法论 + 2025 综述）": "V. Humanoid Robot Modeling & Simulation Platforms (Dual-Sim Cross-Validation Methodology + 2025 Survey)",
    "六、认知架构 / 具身认知（新增 2 本英文权威教材）": "VI. Cognitive Architecture / Embodied Cognition (2 New Authoritative English Textbooks)",
    "外部生态资源映射补充（2026-11-24 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-11-24 Collection)",
    "2026-11-25 采集（关键词 6 组）": "2026-11-25 Collection (6 Keyword Groups)",
    "一、具身智能新教材（新增 1 本专业教材 + 1 本科普著作）": "I. New Embodied-AI Textbooks (1 New Professional Textbook + 1 Popular-Science Book)",
    "二、系统建模与仿真（新增 2 本教材 + 1 份课程大纲）": "II. Systems Modeling and Simulation (2 New Textbooks + 1 Course Syllabus)",
    "三、平行智能 / ACP 方法（新增 1 篇 2026 权威英文论文 + 1 场学科建设讲座，仍无新教材）": "III. Parallel Intelligence / ACP (1 New 2026 Authoritative English Paper + 1 Discipline-Building Lecture, Still No New Textbooks)",
    "四、数字孪生教育课程设计案例（新增 1 门国家级慕课 + 2 门国际课程）": "IV. Digital Twin Education Course Design Cases (1 New National MOOC + 2 International Courses)",
    "五、人形机器人建模仿真平台（2026 实景实训政策 + 评测标准化 + 选型决策树）": "V. Humanoid Robot Modeling & Simulation Platforms (2026 Real-World Training Policy + Evaluation Standardization + Selection Decision Tree)",
    "六、认知架构 / 具身认知（新增 1 本英文应用专著 + 1 条版本口径更新）": "VI. Cognitive Architecture / Embodied Cognition (1 New English Application Monograph + 1 Version-Baseline Update)",
    "外部生态资源映射补充（2026-11-25 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-11-25 Collection)",
    "2026-11-26 采集（关键词 6 组）": "2026-11-26 Collection (6 Keyword Groups)",
    "一、具身智能新教材（无全新教材，2 条重量级口径细化）": "I. New Embodied-AI Textbooks (No Brand-New Textbooks, 2 Major Baseline Refinements)",
    "二、系统建模与仿真（新增 2 本，FlexSim 工具线 + 参数化建模路线）": "II. Systems Modeling and Simulation (2 New, FlexSim Tool Line + Parametric Modeling Route)",
    "三、平行智能 / ACP 方法（新增 1 篇场景化应用权威长文，仍无新教材）": "III. Parallel Intelligence / ACP (1 New Authoritative Scenario-Application Article, Still No New Textbooks)",
    "四、数字孪生教育课程设计案例（新增 1 个国家级高职专业 + 1 套微专业培养方案 + 1 个教学方法案例 + 2 门课程）": "IV. Digital Twin Education Course Design Cases (1 New National Vocational Major + 1 Micro-Major Curriculum + 1 Teaching-Method Case + 2 Courses)",
    "五、人形机器人建模仿真平台（论文计量趋势 + 教学三段式学习路径 + 新平台族）": "V. Humanoid Robot Modeling & Simulation Platforms (Bibliometric Trends + Three-Stage Teaching Path + New Platform Family)",
    "六、认知架构 / 具身认知（无新教材，2 条权威口径厘清）": "VI. Cognitive Architecture / Embodied Cognition (No New Textbooks, 2 Authoritative Baselines Clarified)",
    "外部生态资源映射补充（2026-11-26 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-11-26 Collection)",
    "待跟进清单（滚动）": "Follow-up Checklist (Rolling)",
    "外部生态资源映射（2026-11-18 素材采集）": "External Ecosystem Resource Mapping (2026-11-18 Collection)",

    # ---- methodology assessment of the embodied-AI introductory textbook ----
    "具身智能专业导论方法论与赛事指导价值评估.md": "Methodology Assessment of the Embodied-AI Introductory Textbook and Its Guiding Value for Competitions.md",
    "具身智能专业导论方法论与赛事指导价值评估": "Methodology Assessment of the Embodied-AI Introductory Textbook and Its Guiding Value for Competitions",
    "一、结论": "I. Conclusion",
    "二、教材概况": "II. Textbook Overview",
    "三、方法论骨架：七章一条主线": "III. Methodology Framework: Seven Chapters, One Main Line",
    "四、普适性的三个硬依据": "IV. Three Hard Reasons for Universality",
    "依据一：教材用真实赛事自证方法论，而非空谈": "Basis 1: The Textbook Proves Its Methodology with a Real Competition, Not Empty Talk",
    "依据二：PCA 闭环 + ACP 是赛事的通用范式": "Basis 2: The PCA Loop + ACP Is the Universal Paradigm of Competitions",
    "依据三：配套 6 个递进实验，天然对应参赛全生命周期": "Basis 3: Six Progressive Labs Map Naturally onto the Full Competition Lifecycle",
    "五、与赛事知识的关系：方法论层 × 赛事层互补": "V. Relation to Competition Knowledge: Methodology Level x Competition Level, Complementary",
    "六、边界与局限（如实说明）": "VI. Boundaries and Limitations (Stated as They Are)",
    "七、使用建议": "VII. Usage Suggestions",
    "来源说明": "Source Notes",

    # ---- usage case study (Ant LingBot embodied large model challenge path) ----
    "知识图谱使用案例-蚂蚁灵波参赛路径.md": "Knowledge Graph Usage Case - Ant LingBot Participation Path.md",
    "知识图谱使用案例 · 以蚂蚁灵波具身大模型挑战赛参赛路径为例": "Knowledge Graph Usage Case: The Ant LingBot Embodied Large Model Challenge Participation Path",
    "二、案例背景：一名学生想参加蚂蚁灵波具身大模型挑战赛": "II. Case Background: A Student Wants to Join the Ant LingBot Embodied Large Model Challenge",
    "步骤 2｜定位赛事节点:搜索「蚂蚁灵波」": "Step 2 | Locate Event Nodes: Search 'Ant LingBot'",
    "步骤 3｜锁定关键问题:评测口径": "Step 3 | Pin Down the Key Question: Evaluation Rules",

    # ---- usage case study (IVFC2026 participation path) ----
    "知识图谱使用案例-IVFC2026参赛路径.md": "Knowledge Graph Usage Case - IVFC2026 Participation Path.md",
    "知识图谱使用案例 · 以 IVFC2026 参赛路径为例": "Knowledge Graph Usage Case: The IVFC2026 Participation Path",
    "一、核心用法：图谱是索引,原文才是内容": "I. Core Usage: The Graph Is an Index, the Corpus Is the Content",
    "二、案例背景：一名学生想参加 IVFC2026": "II. Case Background: A Student Wants to Join IVFC2026",
    "步骤 1｜全局感知：先问图谱有多大、有哪些社区": "Step 1 | Global View: How Large Is the Graph and What Communities Exist",
    "步骤 2｜定位赛事节点:搜索「IVFC2026」": "Step 2 | Locate Event Nodes: Search 'IVFC2026'",
    "步骤 3｜锁定关键问题:评分口径": "Step 3 | Pin Down the Key Question: Scoring Rules",
    "步骤 4｜溯源:把原文取回来（关键一步）": "Step 4 | Trace to Source: Retrieve the Original Text (Key Step)",
    "步骤 5｜从赛事反查学习路径:能力域—知识模块—教材": "Step 5 | Reverse-Map the Learning Path: Ability Domain - Knowledge Module - Textbook",
    "步骤 6｜按「先习而后学」排出学习顺序": "Step 6 | Sequence Learning by 'Practice Before Theory'",
    "三、案例小结:图谱的正确打开方式": "III. Case Summary: The Right Way to Use the Graph",
    "四、给 agent 的一段可复用提示词": "IV. A Reusable Prompt for Agents",
    "五、相关阅读": "V. Further Reading",

    # ---- capability graph design: ontology structure centered on capability ----
    "能力图谱设计-以能力为中枢的本体结构.md": "Capability Graph Design - Ontology Structure Centered on Capability.md",
    "能力图谱设计 · 以能力为中枢的本体结构": "Capability Graph Design - Ontology Structure Centered on Capability",
    "一、目标对齐": "I. Goal Alignment",
    "二、能力图谱与知识图谱的本质区别": "II. The Fundamental Difference Between a Capability Graph and a Knowledge Graph",
    "三、核心实体（围绕能力的本体结构）": "III. Core Entities (Ontology Structure Centered on Capability)",
    "3.1 能力（Capability）——图谱中枢": "3.1 Capability - The Hub of the Graph",
    "3.2 其余实体（能力的呈现与支撑）": "3.2 Other Entities (Presentation and Support of Capability)",
    "四、核心关系（能力的呈现逻辑）": "IV. Core Relationships (The Presentation Logic of Capability)",
    "4.1 主关系：呈现": "4.1 Core Relationship: Presentation",
    "4.2 支撑关系（能力的全生命周期）": "4.2 Supporting Relationships (The Full Lifecycle of Capability)",
    "五、现有语料如何映射到能力图谱": "V. How the Existing Corpus Maps onto the Capability Graph",
    "六、与\"本体库数仓底座\"评估的关系": "VI. Relationship to the 'Ontology Data Warehouse Base' Assessment",
    "七、落地路径（能力图谱建设三步）": "VII. Implementation Path (Three Steps to Build the Capability Graph)",
    "八、设计要点与边界": "VIII. Design Points and Boundaries",
    "2026-11-27 采集（关键词 6 组 + 补充核实 1 组）": "2026-11-27 Collection (6 Keyword Groups + 1 Supplementary Verification)",
    "一、具身智能新教材（无全新专业教材，1 条 AI 素养通识备案）": "I. New Embodied Intelligence Textbooks (No Fully New Professional Textbooks, 1 AI-Literacy General-Education Filing)",
    "二、系统建模与仿真（新增 3 门课程，无新教材）": "II. System Modeling and Simulation (3 New Courses, No New Textbooks)",
    "三、平行智能 / ACP 方法（新增 1 篇六概念辨析权威长文 + ACP 应用域素材，仍无新教材）": "III. Parallel Intelligence / ACP (1 New Authoritative Six-Concept Clarification Article + ACP Application-Domain Material, Still No New Textbooks)",
    "四、数字孪生教育课程设计案例（新增 3 个微专业，含首个建筑方向拓展）": "IV. Digital Twin Education Course-Design Cases (3 New Micro-Majors, Including the First Architecture-Track Expansion)",
    "五、人形机器人建模仿真平台（新增 2 条教学路径与实操细则）": "V. Humanoid Robot Modeling and Simulation Platforms (2 New Teaching Paths and Hands-On Details)",
    "六、认知架构 / 具身认知（新增 1 本中文原创权威著作 + 概念界定备案）": "VI. Cognitive Architecture / Embodied Cognition (1 New Original Chinese Authoritative Work + Concept-Definition Filing)",
    "外部生态资源映射补充（2026-11-27 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-11-27 Collection)",
    "2026-11-30 采集（关键词 6 组）": "2026-11-30 Collection (6 Keyword Groups)",
    "一、具身智能新教材（新增 1 本实战教材 + 2 条目录口径细化）": "I. New Embodied Intelligence Textbooks (1 New Hands-On Textbook + 2 Table-of-Contents Refinements)",
    "二、系统建模与仿真（新增 1 本专业教材 + 课程大纲口径细化）": "II. System Modeling and Simulation (1 New Domain Textbook + Syllabus Refinements)",
    "三、平行智能 / ACP 方法（连续第十日无新教材，讲座与案例口径细化）": "III. Parallel Intelligence / ACP (No New Textbooks for the Tenth Consecutive Day, Lecture and Case Refinements)",
    "四、数字孪生教育（今日无全新案例，课程大纲口径细化）": "IV. Digital Twin Education (No Fully New Cases Today, Syllabus Refinements)",
    "五、人形机器人建模仿真平台（版本口径更新 + 平台生态补充）": "V. Humanoid Robot Modeling and Simulation Platforms (Version Updates + Platform Ecosystem Supplements)",
    "六、认知架构 / 具身认知（新增 1 本英文开源教材 + 目录口径细化）": "VI. Cognitive Architecture / Embodied Cognition (1 New Open-Source English Textbook + Table-of-Contents Refinements)",
    "外部生态资源映射补充（2026-11-30 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-11-30 Collection)",
    "2026-12-01 采集（关键词 6 组）": "2026-12-01 Collection (6 Keyword Groups)",
    "一、具身智能新教材（新增 2 本工程/产教教材 + 出版口径核实）": "I. New Embodied Intelligence Textbooks (2 New Engineering/Industry-Education Textbooks + Publication Refinements)",
    "二、系统建模与仿真（新增 1 本案例驱动教材 + 课程平台数据口径细化）": "II. System Modeling and Simulation (1 New Case-Driven Textbook + Course/Platform Data Refinements)",
    "三、平行智能 / ACP 方法（新增 2 篇学报论文 + 1 条大会报告口径备案，连续第十一日无新教材）": "III. Parallel Intelligence / ACP (2 New Journal Papers + 1 Conference-Report Filing, No New Textbooks for the Eleventh Consecutive Day)",
    "四、数字孪生教育（新增 2 个专业/课程案例，含首个水利方向）": "IV. Digital Twin Education (2 New Program/Course Cases, Including the First Water-Conservancy Track)",
    "五、人形机器人建模仿真平台（新增 3 类平台生态 + 实训平台建设方法论）": "V. Humanoid Robot Modeling and Simulation Platforms (3 New Platform-Ecosystem Entries + Lab-Building Methodology)",
    "六、认知架构 / 具身认知（今日无全新专著，权威著作目录与版本口径细化）": "VI. Cognitive Architecture / Embodied Cognition (No Fully New Monographs Today, Table-of-Contents and Edition Refinements)",
    "外部生态资源映射补充（2026-12-01 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-01 Collection)",
    "2026-12-02 采集（关键词 6 组）": "2026-12-02 Collection (6 Keyword Groups)",
    "一、具身智能新教材（新增 1 本高职通识教材 + 1 份行业白皮书 + 权威行业分析）": "I. New Embodied Intelligence Textbooks (1 New Vocational General-Education Textbook + 1 Industry White Paper + Authoritative Industry Analysis)",
    "二、系统建模与仿真（新增 2 本 MATLAB 平台教材）": "II. System Modeling and Simulation (2 New MATLAB-Platform Textbooks)",
    "三、平行智能 / ACP 方法（连续第十二日无新教材，论文全文与目录口径细化）": "III. Parallel Intelligence / ACP (No New Textbooks for the Twelfth Consecutive Day, Full-Text and Table-of-Contents Refinements)",
    "四、数字孪生教育（新增 5 本教材，含首个 NX MCD 技能大赛参考书）": "IV. Digital Twin Education (5 New Textbooks, Including the First NX MCD Skills-Competition Reference Book)",
    "五、人形机器人建模仿真平台（新增 1 份学会权威方法论长文 + 平台生态补充）": "V. Humanoid Robot Modeling and Simulation Platforms (1 New Authoritative Society Methodology Article + Platform-Ecosystem Supplements)",
    "六、认知架构 / 具身认知（新增 1 本 Vernon 系列教材 + OUP 完整目录口径细化）": "VI. Cognitive Architecture / Embodied Cognition (1 New Vernon-Series Textbook + OUP Full Table-of-Contents Refinement)",
    "外部生态资源映射补充（2026-12-02 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-02 Collection)",
    "2026-12-03 采集（关键词 6 组）": "2026-12-03 Collection (6 Keyword Groups)",
    "一、具身智能新教材（新增 1 套成体系中文开源教程 + 1 门通识课）": "I. New Embodied Intelligence Textbooks (1 New Systematic Chinese Open-Source Tutorial + 1 General-Education Course)",
    "二、系统建模与仿真（新增 1 门国家平台完整大纲课 + 2 门专业仿真课 + 1 门课程设计形态）": "II. System Modeling and Simulation (1 National-Platform Course with Full Syllabus + 2 Professional Simulation Courses + 1 Course-Design Format)",
    "三、平行智能 / ACP 方法（连续第十三日无新教材，仅已入库百科口径与讲师中介文）": "III. Parallel Intelligence / ACP (No New Textbooks for the Thirteenth Consecutive Day, Only Archived Encyclopedia Entries and Lecturer-Agency Articles)",
    "四、数字孪生教育（新增 1 本正式出版教材 + 1 门英文高校课程 + 1 个融合教学模式案例）": "IV. Digital Twin Education (1 New Formally Published Textbook + 1 English University Course + 1 Integrated Teaching-Model Case)",
    "五、人形机器人建模仿真平台（新增 NVIDIA GTC Berlin 系列发布 + 首个系统化「仿真评测层」+ 跨平台统一接口）": "V. Humanoid Robot Modeling and Simulation Platforms (New NVIDIA GTC Berlin Announcements + First Systematic Simulation-Evaluation Layer + Cross-Platform Unified Interface)",
    "六、认知架构 / 具身认知（新增 1 本英文认知科学权威教材 + 来源升格备案）": "VI. Cognitive Architecture / Embodied Cognition (1 New Authoritative English Cognitive-Science Textbook + Source-Upgrade Record)",
    "外部生态资源映射补充（2026-12-03 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-03 Collection)",
    "2026-12-04 采集（关键词 6 组 + 补充 2 组）": "2026-12-04 Collection (6 Keyword Groups + 2 Supplementary Groups)",
    "一、具身智能教材（新增 2 套产教教材体系建设动态 + 竞品布局口径细化）": "I. Embodied Intelligence Textbooks (2 New Industry-Education Textbook-System Developments + Competitor-Layout Refinements)",
    "二、系统建模与仿真（新增 3 本交通/ABM/SysML v2 教材 + 2 条目录口径细化）": "II. System Modeling and Simulation (3 New Traffic/ABM/SysML v2 Textbooks + 2 Table-of-Contents Refinements)",
    "三、平行智能 / ACP 方法（新增 1 篇跨界 Nature 子刊论文 + 讲座官方来源升格，连续第十四日无新教材）": "III. Parallel Intelligence / ACP (1 New Cross-Disciplinary Nature-Subjournal Paper + Official Source Upgrade for a Lecture, No New Textbooks for the Fourteenth Consecutive Day)",
    "四、数字孪生教育（新增 2 个专业/课程建设案例 + 2 条来源升格口径细化）": "IV. Digital Twin Education (2 New Program/Course-Development Cases + 2 Source-Upgrade Refinements)",
    "五、人形机器人建模仿真平台（今日无全新平台发布，仅选型边界口径备案）": "V. Humanoid Robot Modeling and Simulation Platforms (No Fully New Platform Releases Today, Only Selection-Boundary Filings)",
    "六、认知架构 / 具身认知（新增 1 门国内通识课 + 2 门英文课程 + 1 条商业营销剔除）": "VI. Cognitive Architecture / Embodied Cognition (1 New Domestic General-Education Course + 2 English Courses + 1 Commercial-Marketing Exclusion)",
    "外部生态资源映射补充（2026-12-04 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-04 Collection)",
    "2026-12-05 采集（关键词 6 组 + 补充 4 组）": "2026-12-05 Collection (6 Keyword Groups + 4 Supplementary Groups)",
    "一、具身智能教材（新增 1 本贯通式通识新书 + 1 套动态教材建设方法论 + 2 条口径备案）": "I. Embodied Intelligence Textbooks (1 New Integrative General-Education Book + 1 Dynamic Textbook-Development Methodology + 2 Refinements)",
    "二、系统建模与仿真（今日无全新教材，仅馆藏来源升格与目录口径细化）": "II. System Modeling and Simulation (No Fully New Textbooks Today, Only Library-Source Upgrades and Table-of-Contents Refinements)",
    "三、平行智能 / ACP 方法（新增 1 条「平行出版 / 第三代出版」权威会议口径，连续第十五日无新教材）": "III. Parallel Intelligence / ACP (1 New Authoritative Conference Position on Parallel Publishing / Third-Generation Publishing, No New Textbooks for the Fifteenth Consecutive Day)",
    "四、数字孪生教育（新增 1 条国家层面数字教材政策口径）": "IV. Digital Twin Education (1 New National-Level Digital-Textbook Policy Position)",
    "五、人形机器人建模仿真平台（新增 4 个全新引擎/平台 + 1 项权威会议动态）": "V. Humanoid Robot Modeling and Simulation Platforms (4 New Engines/Platforms + 1 Authoritative Conference Development)",
    "六、认知架构 / 具身认知（新增 1 本具身认知教育应用专著 + 2 条馆藏/书目口径升格）": "VI. Cognitive Architecture / Embodied Cognition (1 New Monograph on Embodied-Cognition Applications in Education + 2 Library/Bibliographic Source Upgrades)",
    "外部生态资源映射补充（2026-12-05 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-05 Collection)",
    "2026-12-06 采集（关键词 6 组 + 补充 3 组）": "2026-12-06 Collection (6 Keyword Groups + 3 Supplementary Groups)",
    "一、具身智能教材（1 本全新教材 + 4 条目录/馆藏口径细化）": "I. Embodied Intelligence Textbooks (1 Fully New Textbook + 4 Table-of-Contents/Library-Source Refinements)",
    "二、系统建模与仿真（1 本全新教材：国产 MWORKS 工具线）": "II. System Modeling and Simulation (1 Fully New Textbook: Domestic MWORKS Toolchain)",
    "三、平行智能 ACP（本轮无全新教材/论文，权威数据库来源升格）": "III. Parallel Intelligence / ACP (No Fully New Textbooks or Papers This Round, Authoritative Database Source Upgrade)",
    "四、数字孪生教育（无全新案例，已入库课程运行数据更新）": "IV. Digital Twin Education (No Fully New Cases, Only Operational-Data Updates for Cataloged Courses)",
    "五、人形机器人仿真平台（3 个全新平台 + 行业专项 Benchmark 方法论）": "V. Humanoid Robot Simulation Platforms (3 Fully New Platforms + Domain-Specific Benchmark Methodology)",
    "六、认知架构 / 具身认知（无全新专著，来源升格与目录细化）": "VI. Cognitive Architecture / Embodied Cognition (No Fully New Monographs, Only Source Upgrades and Table-of-Contents Refinements)",
    "外部生态资源映射补充（2026-12-06 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-06 Collection)",
    "2026-12-07 采集（关键词 6 组 + 补充 6 组）": "2026-12-07 Collection (6 Keyword Groups + 6 Supplementary Groups)",
    "一、具身智能教材（1 本全新教材 + 2 条官方书讯口径细化）": "I. Embodied Intelligence Textbooks (1 Fully New Textbook + 2 Official-Book-News Refinements)",
    "二、系统建模与仿真（1 本全新教材：ns-3 离散事件网络仿真工具线）": "II. System Modeling and Simulation (1 Fully New Textbook: ns-3 Discrete-Event Network Simulation Toolchain)",
    "三、平行智能 ACP（连续多日无新教材，新增 1 篇「六问」批判性验证框架长文）": "III. Parallel Intelligence / ACP (No New Textbooks for Consecutive Days, 1 New Critical Six-Question Validation-Framework Article)",
    "四、数字孪生教育（2 个全新教材/专业案例 + 3 条口径细化 + 1 条剔除）": "IV. Digital Twin Education (2 Fully New Textbook/Program Cases + 3 Refinements + 1 Exclusion)",
    "五、人形机器人仿真平台（1 个全新开源训练包 + 1 项平台生态动态 + 1 条发布口径细化）": "V. Humanoid Robot Simulation Platforms (1 Fully New Open-Source Training Package + 1 Platform-Ecosystem Development + 1 Release Refinement)",
    "六、认知架构 / 具身认知（无全新专著，前言原文与馆藏来源升格）": "VI. Cognitive Architecture / Embodied Cognition (No Fully New Monographs, Preface-Text and Library-Source Upgrades)",
    "外部生态资源映射补充（2026-12-07 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-07 Collection)",
    "2026-12-08 采集（关键词 6 组 + 补充 3 组）": "2026-12-08 Collection (6 Keyword Groups + 3 Supplementary Groups)",
    "一、具身智能教材（1 项权威来源升格 + 1 个师资培训案例）": "I. Embodied Intelligence Textbooks (1 Authoritative-Source Upgrade + 1 Teacher-Training Case)",
    "二、系统建模与仿真（无全新教材，1 条 ISBN 口径备案）": "II. System Modeling and Simulation (No Fully New Textbooks, 1 ISBN-Record Filing)",
    "三、平行智能 ACP（连续多日无新教材/论文，仅已入库词条与广告剔除）": "III. Parallel Intelligence / ACP (No New Textbooks or Papers for Consecutive Days, Only Cataloged Entries and Ad Exclusions)",
    "四、数字孪生教育（无全新案例，2 条课程运行数据更新）": "IV. Digital Twin Education (No Fully New Cases, 2 Course Operational-Data Updates)",
    "五、人形机器人仿真平台（1 个开源人形生态汇总 + Genie Sim 升级版 + 1 个国产引擎 + 2 条口径细化）": "V. Humanoid Robot Simulation Platforms (1 Open-Source Humanoid Ecosystem Index + Genie Sim Upgrade + 1 Domestic Engine + 2 Refinements)",
    "六、认知架构 / 具身认知（1 本通识读物新入库 + 1 条目录口径细化）": "VI. Cognitive Architecture / Embodied Cognition (1 New General-Education Reader + 1 Table-of-Contents Refinement)",
    "外部生态资源映射补充（2026-12-08 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-08 Collection)",
    "2026-12-09 采集（关键词 6 组 + 补充 4 组）": "2026-12-09 Collection (6 Keyword Groups + 4 Supplementary Groups)",
    "一、具身智能教材（2 本全新教材 + 1 条目录口径细化）": "I. Embodied Intelligence Textbooks (2 Fully New Textbooks + 1 Table-of-Contents Refinement)",
    "二、系统建模与仿真（2 门全新国家平台课程 + 1 条课程数据更新）": "II. System Modeling and Simulation (2 Fully New National-Platform Courses + 1 Course-Data Update)",
    "三、平行智能 ACP（连续多日无新教材/新论文，仅已入库词条与广告剔除）": "III. Parallel Intelligence / ACP (No New Textbooks or Papers for Consecutive Days, Only Cataloged Entries and Ad Exclusions)",
    "四、数字孪生教育（1 个全新「AI+数字孪生」微专业案例 + 3 条课程运行数据更新）": "IV. Digital Twin Education (1 Fully New AI+Digital-Twin Micro-Major Case + 3 Course Operational-Data Updates)",
    "五、人形机器人仿真平台（5 份 2026 权威白皮书/产业报告 + 1 条平台来源升格）": "V. Humanoid Robot Simulation Platforms (5 Authoritative 2026 White Papers / Industry Reports + 1 Platform Source Upgrade)",
    "六、具身认知 / 认知架构（无全新专著，2 条馆藏来源升格）": "VI. Embodied Cognition / Cognitive Architecture (No Fully New Monographs, 2 Library-Source Upgrades)",
    "外部生态资源映射补充（2026-12-09 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-09 Collection)",
    "2026-12-10 采集（关键词 6 组 + 补充 2 组）": "2026-12-10 Collection (6 Keyword Groups + 2 Supplementary Groups)",
    "一、具身智能教材（无全新教材，1 条签约动态 + 3 条目录/来源口径细化）": "I. Embodied Intelligence Textbooks (No Fully New Textbooks, 1 Signing Development + 3 Table-of-Contents/Source Refinements)",
    "二、系统建模与仿真（2 本全新教材 + 1 条 ISBN 核实结算 + 2 条目录口径细化）": "II. System Modeling and Simulation (2 Fully New Textbooks + 1 ISBN-Verification Settlement + 2 Table-of-Contents Refinements)",
    "三、平行智能 ACP（新增 1 篇「场景工程」权威长文 + 1 条讲座官方细节补充，教材数仍为 0）": "III. Parallel Intelligence / ACP (1 New Authoritative Article on Scenario Engineering + 1 Official Lecture-Detail Supplement, Textbook Count Still 0)",
    "四、数字孪生教育（无全新案例，4 条官方来源升格 + 实训链路细节）": "IV. Digital Twin Education (No Fully New Cases, 4 Official-Source Upgrades + Practical-Training-Link Details)",
    "五、人形机器人仿真平台（重磅全新 GS-Playground：RSS 2026 + 并行 LiDAR 仿真 + 1 条平台口径细化）": "V. Humanoid Robot Simulation Platforms (Major New GS-Playground: RSS 2026 + Parallel LiDAR Simulation + 1 Platform Refinement)",
    "六、具身认知 / 认知架构（无全新专著，1 条目录细节备案 + 1 条馆藏升格 + 1 条剔除）": "VI. Embodied Cognition / Cognitive Architecture (No Fully New Monographs, 1 Table-of-Contents Filing + 1 Library-Source Upgrade + 1 Exclusion)",
    "外部生态资源映射补充（2026-12-10 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-10 Collection)",
    "2026-12-13 采集（关键词 6 组 + 补充 5 组）": "2026-12-13 Collection (6 Keyword Groups + 5 Supplementary Groups)",
    "一、具身智能教材（2 本全新教材/专著 + 1 本通识候选 + 1 条同名著辨析结算 + 1 条通识备案）": "I. Embodied Intelligence Textbooks (2 Fully New Textbooks/Monographs + 1 General-Education Candidate + 1 Same-Title Disambiguation Settlement + 1 General-Education Filing)",
    "二、系统建模与仿真（1 本全新交通系统教材 + 已入库课程口径不重述）": "II. System Modeling and Simulation (1 Fully New Transportation-Systems Textbook + No Restatement of Cataloged Courses)",
    "三、平行智能 ACP（新增 1 篇「平行认知战」论文 + 1 条期刊态势备案，教材数仍为 0）": "III. Parallel Intelligence / ACP (1 New Parallel Cognitive Warfare Paper + 1 Journal-Landscape Filing, Textbook Count Still 0)",
    "四、数字孪生教育（1 本全新教材 + 1 条通识备案 + 3 条课程运行数据更新）": "IV. Digital Twin Education (1 Fully New Textbook + 1 General-Education Filing + 3 Course Operational-Data Updates)",
    "五、人形机器人仿真平台（2 个全新开源框架 + 1 份分层工具链权威长文 + 1 条版本口径待核）": "V. Humanoid Robot Simulation Platforms (2 Fully New Open-Source Frameworks + 1 Authoritative Layered-Toolchain Article + 1 Version-Record Pending Verification)",
    "六、具身认知 / 认知架构（1 本全新专著 + 1 本权威新书备案 + 2 条来源升格/候选备案）": "VI. Embodied Cognition / Cognitive Architecture (1 Fully New Monograph + 1 Authoritative New-Book Filing + 2 Source-Upgrade/Candidate Filings)",
    "外部生态资源映射补充（2026-12-13 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-13 Collection)",
    "2026-12-14 采集（关键词 6 组 + 补充 6 组）": "2026-12-14 Collection (6 Keyword Groups + 6 Supplementary Groups)",
    "一、具身智能教材（1 本全新候选 + 1 条来源升格 + 1 条候选维持）": "I. Embodied Intelligence Textbooks (1 Fully New Candidate + 1 Source Upgrade + 1 Candidate Maintained)",
    "二、系统建模与仿真（2 本全新教材 + 1 条目录口径细化）": "II. System Modeling and Simulation (2 Fully New Textbooks + 1 Table-of-Contents Refinement)",
    "三、平行智能 ACP（1 条权威概念发言 + 1 篇全新学报论文 + 1 条期刊来源升格，教材数仍为 0）": "III. Parallel Intelligence / ACP (1 Authoritative Concept Statement + 1 Fully New Journal Paper + 1 Journal-Source Upgrade, Textbook Count Still 0)",
    "四、数字孪生教育（1 本全新教材 + 1 条同书来源升格 + 3 条课程运行数据更新）": "IV. Digital Twin Education (1 Fully New Textbook + 1 Same-Book Source Upgrade + 3 Course Operational-Data Updates)",
    "五、人形机器人仿真平台（3 个全新开源平台 + 1 条权威趋势报告 + 1 条版本口径待核）": "V. Humanoid Robot Simulation Platforms (3 Fully New Open-Source Platforms + 1 Authoritative Trend Report + 1 Version-Record Pending Verification)",
    "六、具身认知 / 认知架构（1 本全新英文专著备案 + 2 条馆藏/同书来源升格）": "VI. Embodied Cognition / Cognitive Architecture (1 Fully New English Monograph Filing + 2 Library/Same-Book Source Upgrades)",
    "外部生态资源映射补充（2026-12-14 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-14 Collection)",
    "2026-12-15 采集（关键词 6 组 + 补充 4 组）": "2026-12-15 Collection (6 Keyword Groups + 4 Supplementary Groups)",
    "一、具身智能教材（无全新教材，4 条馆藏/书页来源升格）": "I. Embodied Intelligence Textbooks (No Fully New Textbooks, 4 Library/Book-Page Source Upgrades)",
    "二、系统建模与仿真（1 本全新教材 + 1 条官方书页来源升格）": "II. System Modeling and Simulation (1 Fully New Textbook + 1 Official Book-Page Source Upgrade)",
    "三、平行智能 ACP（1 篇 2026 全新应用域论文 + 1 篇权威综述备案 + 3 篇方法论旧论文备案，教材数仍为 0）": "III. Parallel Intelligence / ACP (1 Fully New 2026 Application-Domain Paper + 1 Authoritative Review Filing + 3 Methodology Classic-Paper Filings, Textbook Count Still 0)",
    "四、数字孪生教育（1 份欧盟权威教学法手册 + 1 个全新微专业 + 1 份培养方案 + 3 条来源升格）": "IV. Digital Twin Education (1 Authoritative EU Pedagogy Handbook + 1 Fully New Micro-Major + 1 Training Program + 3 Source Upgrades)",
    "五、人形机器人仿真平台（2 个全新开源框架 + 1 条开源硬件备案 + 1 条版本口径结算佐证）": "V. Humanoid Robot Simulation Platforms (2 Fully New Open-Source Frameworks + 1 Open-Source Hardware Filing + 1 Version-Record Settlement Evidence)",
    "六、具身认知 / 认知架构（1 本全新中文教材 + 2 条来源升格/目录细化）": "VI. Embodied Cognition / Cognitive Architecture (1 Fully New Chinese Textbook + 2 Source-Upgrade/Table-of-Contents Refinements)",
    "外部生态资源映射补充（2026-12-15 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-15 Collection)",
    "2026-12-16 采集（关键词 6 组 + 补充 3 组）": "2026-12-16 Collection (6 Keyword Groups + 3 Supplementary Groups)",
    "一、具身智能教材（3 本全新中文教材 + 1 本英文专著备案）": "I. Embodied Intelligence Textbooks (3 Fully New Chinese Textbooks + 1 English Monograph Filing)",
    "二、系统建模与仿真（1 本全新教材 + 3 门课程运行数据更新）": "II. System Modeling and Simulation (1 Fully New Textbook + 3 Course Operational-Data Updates)",
    "三、平行智能 ACP（1 篇 12-15 权威访谈，教材数仍为 0）": "III. Parallel Intelligence / ACP (1 Authoritative Interview from 12-15, Textbook Count Still 0)",
    "四、数字孪生教育（1 门全新短课 + 3 条课程运行数据更新）": "IV. Digital Twin Education (1 Fully New Short Course + 3 Course Operational-Data Updates)",
    "五、人形机器人仿真平台（2 套全新 R2S2R 全链路系统 + 1 个开源遥操作框架 + 1 条备案）": "V. Humanoid Robot Simulation Platforms (2 Fully New End-to-End R2S2R Systems + 1 Open-Source Teleoperation Framework + 1 Filing)",
    "六、具身认知 / 认知架构（1 本全新英文权威工具书 + 1 条备案）": "VI. Embodied Cognition / Cognitive Architecture (1 Fully New Authoritative English Reference Book + 1 Filing)",
    "外部生态资源映射补充（2026-12-16 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-16 Collection)",
    "2026-12-17 采集（关键词 6 组 + 补充 3 组）": "2026-12-17 Collection (6 Keyword Groups + 3 Supplementary Groups)",
    "一、具身智能教材（1 本全新中文教材 + 1 本全新英文专著 + 2 条来源升格）": "I. Embodied Intelligence Textbooks (1 Fully New Chinese Textbook + 1 Fully New English Monograph + 2 Source Upgrades)",
    "二、系统建模与仿真（2 本全新教材 + 1 条来源升格）": "II. System Modeling and Simulation (2 Fully New Textbooks + 1 Source Upgrade)",
    "三、平行智能 ACP（1 篇全新 K-12 教学学报论文 + 2 条权威来源升格，教材数仍为 0）": "III. Parallel Intelligence / ACP (1 Fully New K-12 Teaching Journal Paper + 2 Authoritative Source Upgrades, Textbook Count Still 0)",
    "四、数字孪生教育（3 本全新教材 + 1 条 ISBN 口径升格 + 1 条国家政策口径）": "IV. Digital Twin Education (3 Fully New Textbooks + 1 ISBN-Record Upgrade + 1 National Policy Entry)",
    "五、人形机器人仿真平台（1 个全栈开源运控框架 + 1 份白皮书级工程长文 + 3 条平台/生态更新）": "V. Humanoid Robot Simulation Platforms (1 Full-Stack Open-Source Motion-Control Framework + 1 White-Paper-Level Engineering Article + 3 Platform/Ecosystem Updates)",
    "六、具身认知 / 认知架构（1 本全新 MIT Press 权威专著 + 2 条来源升格）": "VI. Embodied Cognition / Cognitive Architecture (1 Fully New Authoritative MIT Press Monograph + 2 Source Upgrades)",
    "七、赛事与生态权威动态（CICC 2026 第二届具身智能系统及应用大会，新增独立节）": "VII. Authoritative Competition and Ecosystem Developments (CICC 2026 2nd Embodied Intelligence Systems and Applications Conference, New Dedicated Section)",
    "外部生态资源映射补充（2026-12-17 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-17 Collection)",
    "2026-12-18 采集（关键词 6 组 + 补充 3 组）": "2026-12-18 Collection (6 Keyword Groups + 3 Supplementary Groups)",
    "一、具身智能教材（2 本全新教材 + 1 本全新通识教材 + 3 条来源升格/版本备案）": "I. Embodied Intelligence Textbooks (2 Fully New Textbooks + 1 Fully New General-Education Textbook + 3 Source-Upgrade/Version Filings)",
    "二、系统建模与仿真（无全新教材，1 条国家级规划教材来源升格）": "II. System Modeling and Simulation (No Fully New Textbooks, 1 National-Level Planning Textbook Source Upgrade)",
    "三、平行智能 ACP（1 篇全新院刊英文权威论文 + 1 条 Nature 官方访谈来源升格，教材数仍为 0）": "III. Parallel Intelligence / ACP (1 Fully New Authoritative English Journal Paper + 1 Nature Official Interview Source Upgrade, Textbook Count Still 0)",
    "四、数字孪生教育（4 个全新微专业 + 4 条来源升格/运行数据更新）": "IV. Digital Twin Education (4 Fully New Micro-Majors + 4 Source-Upgrade/Operational-Data Updates)",
    "五、人形机器人仿真平台（3 个全新评测基准 + 1 条产业数据 + 2 条版本/生态结算佐证）": "V. Humanoid Robot Simulation Platforms (3 Fully New Evaluation Benchmarks + 1 Industry-Data Entry + 2 Version/Ecosystem Settlement Evidences)",
    "六、具身认知 / 认知架构（无全新专著，4 条来源升格/口径细化）": "VI. Embodied Cognition / Cognitive Architecture (No Fully New Monographs, 4 Source-Upgrade/Record Refinements)",
    "外部生态资源映射补充（2026-12-18 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-18 Collection)",
    "2026-12-19 采集（关键词 6 组 + 补充 2 组）": "2026-12-19 Collection (6 Keyword Groups + 2 Supplementary Groups)",
    "一、具身智能教材（1 本全新教材 + 重复命中说明）": "I. Embodied Intelligence Textbooks (1 Fully New Textbook + Duplicate-Hit Note)",
    "二、系统建模与仿真（1 本全新教材 + 1 门全新课程大纲 + 重复命中说明）": "II. System Modeling and Simulation (1 Fully New Textbook + 1 Fully New Course Syllabus + Duplicate-Hit Note)",
    "三、平行智能 ACP（3 篇全新论文 + 教材数仍为 0）": "III. Parallel Intelligence / ACP (3 Fully New Papers + Textbook Count Still 0)",
    "四、数字孪生教育（2 个全新微专业 + 重复命中说明）": "IV. Digital Twin Education (2 Fully New Micro-Majors + Duplicate-Hit Note)",
    "五、人形机器人仿真平台（2 个全新开源资源 + 2 条来源升格）": "V. Humanoid Robot Simulation Platforms (2 Fully New Open-Source Resources + 2 Source Upgrades)",
    "六、具身认知 / 认知架构（无全新专著，3 条多书商来源升格）": "VI. Embodied Cognition / Cognitive Architecture (No Fully New Monographs, 3 Multi-Bookseller Source Upgrades)",
    "外部生态资源映射补充（2026-12-19 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-19 Collection)",
    "2026-12-20 采集（关键词 6 组 + 补充 4 组）": "2026-12-20 Collection (6 Keyword Groups + 4 Supplementary Groups)",
    "一、具身智能教材（2 本全新教材 + 1 本候选升格 + 2 条通识备案）": "I. Embodied Intelligence Textbooks (2 Fully New Textbooks + 1 Candidate Upgrade + 2 General-Education Filings)",
    "二、系统建模与仿真（无全新教材，7 条重复命中说明）": "II. System Modeling and Simulation (No Fully New Textbooks, 7 Duplicate-Hit Notes)",
    "三、平行智能 ACP（1 篇全新论文 + 教材数仍为 0）": "III. Parallel Intelligence / ACP (1 Fully New Paper + Textbook Count Still 0)",
    "四、数字孪生教育（无全新案例，重复命中说明）": "IV. Digital Twin Education (No Fully New Cases, Duplicate-Hit Note)",
    "五、人形机器人仿真平台（2 个全新评测/模型 + 4 条权威来源升格）": "V. Humanoid Robot Simulation Platforms (2 Fully New Evaluations/Models + 4 Authoritative-Source Upgrades)",
    "六、具身认知 / 认知架构（3 本全新中文教材/专著 + 重复命中说明）": "VI. Embodied Cognition / Cognitive Architecture (3 Fully New Chinese Textbooks/Monographs + Duplicate-Hit Note)",
    "外部生态资源映射补充（2026-12-20 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-20 Collection)",
    "2026-12-21 采集（关键词 6 组 + 补充 4 组）": "2026-12-21 Collection (6 Keyword Groups + 4 Supplementary Groups)",
    "一、具身智能教材（1 项权威教材资助公示 + 1 本新教材方向备案 + 2 条通识/来源备案）": "I. Embodied Intelligence Textbooks (1 Authoritative Textbook Funding Announcement + 1 New Textbook Direction Filing + 2 General-Education/Source Filings)",
    "二、系统建模与仿真（无全新教材/课程，重复命中说明）": "II. System Modeling and Simulation (No Fully New Textbooks/Courses, Duplicate-Hit Note)",
    "三、平行智能 ACP（1 篇全新具身群体智能专刊序言 + 1 条技术备案，教材数仍为 0）": "III. Parallel Intelligence / ACP (1 Fully New Embodied Swarm Intelligence Special-Issue Preface + 1 Technical Filing, Textbook Count Still 0)",
    "四、数字孪生教育（无全新案例，重复命中说明）": "IV. Digital Twin Education (No Fully New Cases, Duplicate-Hit Note)",
    "五、人形机器人仿真平台（无全新平台，重复命中说明）": "V. Humanoid Robot Simulation Platforms (No Fully New Platforms, Duplicate-Hit Note)",
    "六、具身认知 / 认知架构（无全新专著，重复命中说明）": "VI. Embodied Cognition / Cognitive Architecture (No Fully New Monographs, Duplicate-Hit Note)",
    "外部生态资源映射补充（2026-12-21 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-21 Collection)",
    "2026-12-23 采集（关键词 6 组）": "2026-12-23 Collection (6 Keyword Groups)",
    "一、具身智能教材（无全新专业教材，自有课程官网运行口径更新）": "I. Embodied Intelligence Textbooks (No Fully New Professional Textbooks, Own Course Website Operational Update)",
    "二、系统建模与仿真（无全新教材，官方目录与编写分工口径细化）": "II. System Modeling and Simulation (No Fully New Textbooks, Official TOC and Author-Contribution Details)",
    "三、平行智能 ACP（2 篇全新应用论文 + 教材数仍为 0）": "III. Parallel Intelligence / ACP (2 Fully New Application Papers + Textbook Count Still 0)",
    "四、数字孪生教育（4 项全新案例/实证，含 1 项量化对照研究）": "IV. Digital Twin Education (4 Fully New Cases/Studies, Including 1 Quantitative Controlled Study)",
    "五、人形机器人仿真平台（1 个开源端到端平台 + 3 个生态补充）": "V. Humanoid Robot Simulation Platforms (1 Open-Source End-to-End Platform + 3 Ecosystem Additions)",
    "六、具身认知 / 认知架构（1 篇中文权威综述 + 6 个全新架构/框架文献）": "VI. Embodied Cognition / Cognitive Architecture (1 Authoritative Chinese Review + 6 Fully New Architecture/Framework Papers)",
    "外部生态资源映射补充（2026-12-23 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-23 Collection)",
    "2026-12-24 采集（关键词 6 组 + 补充 3 组）": "2026-12-24 Collection (6 Keyword Groups + 3 Supplementary Groups)",
    "一、具身智能教材（1 本全新通识读物 + 1 条官方目录细化，无全新专业教材）": "I. Embodied Intelligence Textbooks (1 Fully New General-Education Book + 1 Official TOC Detail, No Fully New Professional Textbooks)",
    "二、系统建模与仿真（无全新教材/课程，目录口径细化）": "II. System Modeling and Simulation (No Fully New Textbooks/Courses, TOC Detail)",
    "三、平行智能 ACP（无全新论文/教材，教材数仍为 0）": "III. Parallel Intelligence / ACP (No Fully New Papers/Textbooks, Textbook Count Still 0)",
    "四、数字孪生教育（2 本全新中文教材 + 3 本全新英文专著 + 2 条运行数据更新）": "IV. Digital Twin Education (2 Fully New Chinese Textbooks + 3 Fully New English Monographs + 2 Operational Data Updates)",
    "五、人形机器人仿真平台（2 个全新全栈开源平台/体系 + 1 个社区评测体系 + 1 个全新评测基准 + 2 条口径细化）": "V. Humanoid Robot Simulation Platforms (2 Fully New Full-Stack Open-Source Platforms/Systems + 1 Community Evaluation System + 1 Fully New Benchmark + 2 Detail Clarifications)",
    "六、具身认知 / 认知架构（2 项 MIT 权威概念词条 + 1 条书目口径细化）": "VI. Embodied Cognition / Cognitive Architecture (2 Authoritative MIT Encyclopedia Entries + 1 Bibliographic Detail)",
    "外部生态资源映射补充（2026-12-24 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-24 Collection)",
    "2026-12-25 采集（关键词 6 组 + 补充 6 组）": "2026-12-25 Collection (6 Keyword Groups + 6 Supplementary Groups)",
    "一、具身智能教材（1 本全新专业教材 + 1 个全新硕士项目 + 1 条官方书讯细化）": "I. Embodied Intelligence Textbooks (1 Fully New Professional Textbook + 1 Fully New Master's Program + 1 Official Book Announcement Detail)",
    "二、系统建模与仿真（无全新教材/课程，如实标注）": "II. System Modeling and Simulation (No Fully New Textbooks/Courses, Explicitly Noted)",
    "三、平行智能 ACP（3 篇全新 2026 学报/期刊论文，教材数仍为 0）": "III. Parallel Intelligence / ACP (3 Fully New 2026 Journal Papers, Textbook Count Still 0)",
    "四、数字孪生教育（1 本全新中文教材 + 2 个全新微专业 + 1 门全新课程 + 1 篇教研论文 + 1 条新职业政策口径）": "IV. Digital Twin Education (1 Fully New Chinese Textbook + 2 Fully New Micro-Majors + 1 Fully New Course + 1 Teaching Research Paper + 1 New-Occupation Policy Note)",
    "五、人形机器人仿真平台（6 个全新 2026-12 评测基准，聚焦过程证据与认知能力）": "V. Humanoid Robot Simulation Platforms (6 Fully New 2026-12 Benchmarks Focusing on Process Evidence and Cognitive Capabilities)",
    "六、具身认知 / 认知架构（1 部全新国际会议论文集 + 1 条权威工具书口径细化）": "VI. Embodied Cognition / Cognitive Architecture (1 Fully New International Conference Proceedings + 1 Authoritative Reference Work Detail)",
    "外部生态资源映射补充（2026-12-25 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-25 Collection)",
    "2026-12-26 采集（关键词 6 组 + 补充 3 组）": "2026-12-26 Collection (6 Keyword Groups + 3 Supplementary Groups)",
    "一、具身智能教材（无全新专业教材；2 条教学大纲/开放获取口径细化 + 1 条挂起项核实）": "I. Embodied Intelligence Textbooks (No Fully New Professional Textbooks; 2 Syllabus/Open-Access Detail Clarifications + 1 Pending-Item Verification)",
    "二、系统建模与仿真（2 本全新教材 + 1 条官方目录/编写分工细化）": "II. System Modeling and Simulation (2 Fully New Textbooks + 1 Official TOC/Author-Contribution Detail)",
    "三、平行智能 ACP（无全新 ACP 专门论文/教材，教材数仍为 0；1 篇团队 2026 新论文补录 + 1 条经典理论一手备案）": "III. Parallel Intelligence / ACP (No Fully New ACP-Specific Papers/Textbooks, Textbook Count Still 0; 1 Team 2026 Paper Added + 1 Classic Primary Theory Record)",
    "四、数字孪生教育（1 本全新「赛项资源转化」教材 + 2 条 ISBN/目录口径细化）": "IV. Digital Twin Education (1 Fully New Competition-Resource-Conversion Textbook + 2 ISBN/TOC Detail Clarifications)",
    "五、人形机器人建模仿真与仿真平台（4 个全新平台/评测体系 + 3 项全新工具/方法 + 1 条生态细化）": "V. Humanoid Robot Modeling, Simulation and Platforms (4 Fully New Platforms/Evaluation Systems + 3 Fully New Tools/Methods + 1 Ecosystem Detail)",
    "六、具身认知 / 认知架构（无全新专著；3 条权威版本/目录口径升格）": "VI. Embodied Cognition / Cognitive Architecture (No Fully New Monographs; 3 Authoritative Edition/TOC Upgrades)",
    "外部生态资源映射补充（2026-12-26 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-26 Collection)",
    "2026-12-27 采集（关键词 6 组 + 补充 6 组）": "2026-12-27 Collection (6 Keyword Groups + 6 Supplementary Groups)",
    "一、具身智能教材（1 本全新英文专著 + 4 门全新课程/教学体系 + 1 条数字教材口径升格）": "I. Embodied Intelligence Textbooks (1 Fully New English Monograph + 4 Fully New Courses/Curriculum Systems + 1 Digital Textbook Edition Upgrade)",
    "二、系统建模与仿真（4 本全新教材 + 2 条垂直行业/国际书目备案）": "II. System Modeling and Simulation (4 Fully New Textbooks + 2 Vertical-Domain/International Bibliography Records)",
    "三、平行智能 ACP（无全新 ACP 专门论文/教材，教材数仍为 0；2 条官方一手来源升格与证据纪律备案）": "III. Parallel Intelligence / ACP (No Fully New ACP-Specific Papers/Textbooks, Textbook Count Still 0; 2 Official Primary-Source Upgrades + 1 Evidence-Discipline Record)",
    "四、数字孪生教育（无全新教材/微专业，重复命中如实标注）": "IV. Digital Twin Education (No Fully New Textbooks/Micro-Majors, Duplicate Hits Explicitly Noted)",
    "五、人形机器人建模仿真与仿真平台（1 个重磅人形全身控制评测基准 + 3 个全新开源仿真/数据框架 + 1 批 Sim2Real 工具链生态）": "V. Humanoid Robot Modeling, Simulation and Platforms (1 Flagship Humanoid Whole-Body Control Benchmark + 3 Fully New Open-Source Simulation/Data Frameworks + 1 Sim2Real Toolchain Ecosystem Batch)",
    "六、具身认知 / 认知架构（2 篇全新权威学术文献 + 1 篇已入库综述的中文深度注解升格）": "VI. Embodied Cognition / Cognitive Architecture (2 Fully New Authoritative Academic Papers + 1 In-Depth Chinese Annotation Upgrade of an Existing Review)",
    "外部生态资源映射补充（2026-12-27 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-27 Collection)",
    # Training, assessment and local learning resources.
    "AI101与深度学习资源映射": "AI 101 and Deep Learning Resource Mapping",
    "AI101与深度学习资源映射.md": "AI 101 and Deep Learning Resource Mapping.md",
    "CARLA 接口生命周期回放": "Replay the CARLA agent lifecycle",
    "IVFC2026 智能车仿真": "IVFC2026 driving simulation",
    "LingBot-VLA 动作窗口对照": "Compare LingBot-VLA execution windows",
    "RoboTwin 最小训练评测流程": "Run a minimal RoboTwin training and evaluation cycle",
    "三项真机任务的录像复核": "Review recordings of three physical tasks",
    "两赛段五等级计分复算": "Recompute scores for both stages and five levels",
    "代码材料与配置一致性审查": "Audit code and configuration consistency",
    "八类论文与实现的教学示例": "Eight Research and Implementation Examples",
    "六本教材的查阅顺序": "Reading Guide to Six Textbooks",
    "分片检查点的单卡迁移": "Migrate sharded checkpoints to a single GPU",
    "切入预测与让行回放": "Replay cut-in prediction and yielding",
    "十二场录音与配套课件": "Twelve Recorded Sessions and Teaching Materials",
    "双场景得分交叉验算": "Cross-check scores for two scene settings",
    "双臂交接与时序协调": "Coordinate dual-arm handoff timing",
    "受遮挡图像的证据约束生成": "Ground generated decisions in occluded images",
    "受限显存下的推理与任务回放": "Replay inference under a memory budget",
    "图像和指令的配对消融": "Ablate paired visual and language inputs",
    "地图约束下的定位恢复": "Recover localization with map constraints",
    "多传感器时序与外参对齐": "Align sensor timing and extrinsics",
    "弯道速度与转向控制对照": "Compare speed and steering control in bends",
    "录音 · 101计划教材与教学资源共享": "Session: AI 101 Textbooks and Shared Teaching Resources",
    "录音 · 与刘剑毅交流实验算力和边缘部署": "Session: Lab Compute and Edge Deployment with Liu Jianyi",
    "录音 · 人工智能概论教材体系与教学案例": "Session: Teaching Cases in Introduction to AI",
    "录音 · 人机协同教学与科研实践": "Session: Human–AI Teaching and Project Work",
    "录音 · 工业机器视觉应用与工程实训": "Session: Industrial Machine Vision Lab",
    "录音 · 智能机器人与具身智能实践课": "Session: Practical Robotics and Embodied Intelligence",
    "录音 · 本科人才培养体系与101计划改革": "Session: Undergraduate Curriculum and AI 101 Reform",
    "录音 · 机器学习课程设计、实验与考核": "Session: Machine Learning Labs and Assessment",
    "录音 · 深度学习工具平台与软硬件协同": "Session: Deep Learning Tools and Hardware–Software Co-design",
    "录音 · 生成模型实验与治理": "Session: Generative Model Labs and Governance",
    "录音 · 自主智能系统的反馈控制教学": "Session: Teaching Feedback Control for Autonomous Systems",
    "录音 · 郑南宁谈教育使命与教学智能体": "Session: Zheng Nanning on Education and Teaching Agents",
    "操作前提与任务分解": "Decompose manipulation tasks with prerequisites",
    "教材《人工智能概论》": "Textbook: Introduction to Artificial Intelligence",
    "教材《智能机器人与具身智能》": "Textbook: Intelligent Robotics and Embodied Intelligence",
    "教材《机器学习方法与应用》": "Textbook: Machine Learning Methods and Applications",
    "教材《生成式人工智能》": "Textbook: Generative Artificial Intelligence",
    "教材《自主智能系统基础》": "Textbook: Foundations of Autonomous Intelligent Systems",
    "教材《自动驾驶理论、算法与实践》": "Textbook: Autonomous Driving Theory, Algorithms and Practice",
    "文件核查与配对规则": "File Checks and Pairing Rules",
    "演示数据血缘与标注复查": "Audit demonstration lineage and annotations",
    "物体与目标容器联合指令验证": "Validate paired object and container instructions",
    "能力训练与评价.md": "Capability training and assessment.md",
    "蚂蚁灵波决赛与真机迁移": "LingBot finals and sim-to-real transfer",
    "蚂蚁灵波双臂仿真": "LingBot dual-arm simulation",
    "行为克隆与留出验证": "Validate behavior cloning on held-out layouts",
    "训练加速与指令泛化实验": "Test training speed and instruction transfer",
    "论文与实现 · Transformer 与指令编码": "Research and Code: Transformers and Instruction Encoding",
    "论文与实现 · YOLO 与目标检测": "Research and Code: YOLO and Object Detection",
    "论文与实现 · 卷积网络与多相机鸟瞰图": "Research and Code: Convolutional Networks and Multi-camera Bird's-eye Views",
    "论文与实现 · 图神经网络与地图拓扑": "Research and Code: Graph Neural Networks and Map Topology",
    "论文与实现 · 强化学习与组合路径优化": "Research and Code: Reinforcement Learning and Routing",
    "论文与实现 · 循环网络与时空预测": "Research and Code: Recurrent Networks and Spatiotemporal Forecasting",
    "论文与实现 · 注意力机制与长序列推理": "Research and Code: Attention Mechanisms and Long-context Inference",
    "论文与实现 · 生成模型与条件图像转换": "Research and Code: Generative Models and Conditional Image Translation",
    "负载补偿和故障回退仿真": "Simulate payload compensation and fault recovery",
    "赛事能力训练与评价": "Competition capability training and assessment",
    "跨路线策略验证": "Validate policies on held-out routes",
    "透明物体分割与视觉提示": "Segment transparent objects with visual prompts",
    "隔离环境中的智能车包复现": "Reproduce a driving package in isolation",
    "1. 资源库总体验证": "1. Overall Resource Library Validation",
    "2. 赛事规则和赛题来源": "2. Competition Rules and Task Sources",
    "3. 周例会与备赛证据": "3. Weekly Meetings and Preparation Evidence",
    "3.1 第二十二届规则和赛题材料": "3.1 Rules and Task Materials of the 22nd Edition",
    "3.2 周报汇总中的训练和工程证据": "3.2 Training and Engineering Evidence in Weekly Report Summaries",
    "3.3 会议导读中的知识图谱和验收证据": "3.3 Knowledge Graph and Acceptance Evidence in Meeting Guides",
    "3.4 其他周例会补充证据": "3.4 Supplementary Evidence from Other Weekly Meetings",
    "4. 接入 V1.1 的建议节点": "4. Suggested Nodes for V1.1 Integration",
    "5. 证据边界": "5. Evidence Boundaries",
    "一、赛事身份与资料边界": "I. Competition Identity and Source Boundaries",
    "七、资源库中的历史规则证据（用于演进对照）": "VII. Historical Rule Evidence in the Resource Library (for Evolution Comparison)",
    "三、赛事共用工程约束与里程碑": "III. Shared Engineering Constraints and Milestones",
    "二、当前纳入的四个组别": "II. Four Currently Included Categories",
    "五、评分和验收口径": "V. Scoring and Acceptance Criteria",
    "先习而后学路径": "Practice First, Learn Later Path",
    "全国大学生智能汽车竞赛 · 赛事—能力域—知识模块映射": "National College Student Intelligent Car Competition - Competition, Capability Domain and Knowledge Module Mapping",
    "全国大学生智能汽车竞赛.md": "National College Student Intelligent Car Competition.md",
    "全国大学生智能汽车竞赛_资源扫描证据索引.md": "National College Student Intelligent Car Competition_Resource Scan Evidence Index.md",
    "全国大学生智能汽车竞赛资源扫描证据索引": "National College Student Intelligent Car Competition Resource Scan Evidence Index",
    "全国大学生智能汽车竞赛赛事知识映射.md": "National College Student Intelligent Car Competition Knowledge Mapping.md",
    "全国大学生智能汽车竞赛（第22届备赛基线）": "National College Student Intelligent Car Competition (22nd Edition Preparation Baseline)",
    "六、与另外两项赛事的边界": "VI. Boundaries with the Other Two Competitions",
    "凌空飞渡": "Aerial Traverse",
    "双驰合璧": "Dual-Vehicle Coordination",
    "四、赛事牵引的能力要求": "IV. Capability Requirements Driven by the Competition",
    "四组别能力映射细目": "Detailed Capability Mapping for the Four Categories",
    "穿针引线": "Needle Threading",
    "第一阶：先参赛": "Stage 1: Compete First",
    "第三阶：验证迭代": "Stage 3: Validate and Iterate",
    "第二阶：按问题回溯知识": "Stage 2: Trace Knowledge by Problem",
    "训练案例与评价指标建议": "Suggested Training Cases and Evaluation Metrics",
    "证据与业务确认": "Evidence and Business Confirmation",
    "雾境驰援": "Fog Rescue",
    "2026-12-28 采集（关键词 6 组 + 补充 6 组）": "2026-12-28 Collection (6 Keyword Groups + 6 Supplementary Groups)",
    "一、具身智能教材（3 门全新开源课程/互动教材 + 1 条运行数据更新）": "I. Embodied Intelligence Textbooks (3 Fully New Open-Source Courses/Interactive Textbooks + 1 Usage Data Update)",
    "二、系统建模与仿真（无全新教材/课程，重复命中如实标注）": "II. System Modeling and Simulation (No Fully New Textbooks/Courses, Duplicates Noted Honestly)",
    "三、平行智能 ACP（无全新 ACP 教材，教材数仍为 0；1 篇相邻领域论文备案 + 1 条一手发言口径升格）": "III. Parallel Intelligence and ACP (No Fully New ACP Textbooks, Textbook Count Still 0; 1 Adjacent-Field Paper Filing + 1 First-Hand Speech Source Upgrade)",
    "四、数字孪生教育（1 本全新中文教材 + 2 本全新 2026-12 英文垂直专著 + 1 条 ISBN 口径核实）": "IV. Digital Twin Education (1 Fully New Chinese Textbook + 2 Fully New December 2026 English Vertical Monographs + 1 ISBN Verification)",
    "五、人形机器人建模仿真与仿真平台（2 个全新 2026-12 评测基准 + 1 个统一对标评测框架 + 1 条课程化平台备案）": "V. Humanoid Robot Modeling, Simulation and Platforms (2 Fully New December 2026 Evaluation Benchmarks + 1 Unified Comparative Evaluation Framework + 1 Course-Platform Filing)",
    "六、具身认知 / 认知架构（1 项权威认知架构体系 + 2 篇认知科学/范式反思论文 + 2 篇分层架构预印本）": "VI. Embodied Cognition / Cognitive Architecture (1 Authoritative Cognitive Architecture System + 2 Cognitive Science / Paradigm Reflection Papers + 2 Layered-Architecture Preprints)",
    "外部生态资源映射补充（2026-12-28 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-28 Collection)",
    "2026-12-29 采集（关键词 6 组 + 补充 6 组）": "2026-12-29 Collection (6 Keyword Groups + 6 Supplementary Groups)",
    "一、具身智能教材（2 本全新 2026-12 教材）": "I. Embodied Intelligence Textbooks (2 Fully New December 2026 Textbooks)",
    "二、系统建模与仿真（3 本全新 2026-12 垂直建模仿真教材 + 1 条馆藏来源升格）": "II. System Modeling and Simulation (3 Fully New December 2026 Vertical Simulation Textbooks + 1 Library Source Upgrade)",
    "三、平行智能 ACP（无全新教材与专门论文，如实标注 0 新增）": "III. Parallel Intelligence and ACP (No Fully New Textbooks or Dedicated Papers, 0 New Honestly Noted)",
    "四、数字孪生教育（2 本全新教材 + 1 门全新智慧树课程 + 1 项规划教材立项 + 1 条知识图谱课程开发模式 + 2 条国际 DT 教育试验台备案）": "IV. Digital Twin Education (2 Fully New Textbooks + 1 New Zhihuishu Course + 1 Planned Textbook Project + 1 Knowledge-Graph Curriculum Development Model + 2 International DT Education Testbed Filings)",
    "五、人形机器人建模仿真与仿真平台（4 个全新 2026-12 arXiv 基准/框架 + 1 条平台全链路口径升格）": "V. Humanoid Robot Modeling, Simulation and Platforms (4 Fully New December 2026 arXiv Benchmarks/Frameworks + 1 Platform Full-Pipeline Source Upgrade)",
    "六、具身认知 / 认知架构（1 本全新 2026-12-28 英文专著 + 3 篇认知架构预印本 + 1 条开放获取来源升格）": "VI. Embodied Cognition / Cognitive Architecture (1 Fully New December 28, 2026 English Monograph + 3 Cognitive Architecture Preprints + 1 Open-Access Source Upgrade)",
    "外部生态资源映射补充（2026-12-29 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-29 Collection)",
    "2026-12-30 采集（关键词 6 组 + 补充 6 组）": "2026-12-30 Collection (6 Keyword Groups + 6 Supplementary Groups)",
    "一、具身智能教材（1 本全新 2026-12-29 实操型主教材 + 1 本英文系统工程专著 + 1 条候选来源升格）": "I. Embodied Intelligence Textbooks (1 Fully New December 29, 2026 Hands-On Main Textbook + 1 English Systems Engineering Monograph + 1 Candidate Source Upgrade)",
    "二、系统建模与仿真（3 本全新教材：系统动力学 / 国产商用 EDA / MBSE 架构设计）": "II. System Modeling and Simulation (3 Fully New Textbooks: System Dynamics / Domestic Commercial EDA / MBSE Architecture Design)",
    "四、数字孪生教育（1 个全新校企共建微专业 + 1 条课程运行数据更新）": "IV. Digital Twin Education (1 Fully New University-Enterprise Micro-Major + 1 Course Operation Data Update)",
    "五、人形机器人建模仿真与仿真平台（1 个重磅全新数据生产平台 + 5 个开源生态项目 + 2 条方法论备案）": "V. Humanoid Robot Modeling, Simulation and Platforms (1 Major Fully New Data Production Platform + 5 Open-Source Ecosystem Projects + 2 Methodology Filings)",
    "六、具身认知 / 认知架构（无全新专著，2 条权威来源升格 + 1 条官方目录升格）": "VI. Embodied Cognition / Cognitive Architecture (No Fully New Monographs, 2 Authoritative Source Upgrades + 1 Official Table-of-Contents Upgrade)",
    "七、课程与学习路径资源（1 条书章级前置关系路线图备案）": "VII. Curriculum and Learning Path Resources (1 Chapter-Level Prerequisite-Graph Roadmap Filing)",
    "外部生态资源映射补充（2026-12-30 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-30 Collection)",
    "2026-12-31 采集（关键词 6 组 + 补充 6 组）": "2026-12-31 Collection (6 Keyword Groups + 6 Supplementary Groups)",
    "一、具身智能教材（1 本全新通识教材 + 1 条候选升格）": "I. Embodied Intelligence Textbooks (1 Fully New General-Education Textbook + 1 Candidate Source Upgrade)",
    "二、系统建模与仿真（1 本全新实践教材 + 1 条书目结算）": "II. System Modeling and Simulation (1 Fully New Practical Textbook + 1 Bibliographic Reconciliation)",
    "三、平行智能 ACP（无全新教材或专门论文，教材数仍为 0）": "III. Parallel Intelligence and ACP (No Fully New Textbooks or Dedicated Papers, Textbook Count Still 0)",
    "四、数字孪生教育（无全新教材/专业，2 条运行数据更新 + 1 个教学法工作坊参考）": "IV. Digital Twin Education (No Fully New Textbooks/Majors, 2 Course Data Updates + 1 Pedagogy Workshop Reference)",
    "五、人形机器人建模仿真与仿真平台（1 个全新大规模基准）": "V. Humanoid Robot Modeling, Simulation and Platforms (1 Fully New Large-Scale Benchmark)",
    "六、认知架构 / 具身认知（1 本全新英文专著 + 1 条官方目录口径）": "VI. Embodied Cognition / Cognitive Architecture (1 Fully New English Monograph + 1 Official Table-of-Contents Verification)",
    "外部生态资源映射补充（2026-12-31 素材采集）": "Supplementary External Ecosystem Resource Mapping (2026-12-31 Collection)",
    "2027-01-01 采集（关键词 6 组 + 补充 6 组）": "2027-01-01 Collection (6 Keyword Groups + 6 Supplementary Groups)",
    "一、具身智能教材（1 本全新 2027-01 图解教材 + 1 本 forthcoming 英文教材）": "I. Embodied Intelligence Textbooks (1 New January 2027 Illustrated Textbook + 1 Forthcoming English Textbook)",
    "二、系统建模与仿真（1 本全新国产工业软件教材）": "II. System Modeling and Simulation (1 New Domestic Industrial Software Textbook)",
    "三、平行智能 ACP（1 篇全新教育应用论文，ACP 教材数仍为 0）": "III. Parallel Intelligence and ACP (1 New Educational Application Paper; ACP Textbook Count Still 0)",
    "四、数字孪生教育（1 项全新规划教材建设案例）": "IV. Digital Twin Education (1 New Planned Textbook Development Case)",
    "五、人形机器人建模仿真与仿真平台（1 项国家标准 + 1 个平台版本更新）": "V. Humanoid Robot Modeling, Simulation and Platforms (1 National Standard + 1 Platform Version Update)",
    "六、认知架构 / 具身认知（无全新专著或课程）": "VI. Cognitive Architecture / Embodied Cognition (No New Monographs or Courses)",
    "外部生态资源映射补充（2027-01-01 素材采集）": "Supplementary External Ecosystem Resource Mapping (2027-01-01 Collection)",
    "2027-01-02 采集（关键词 6 组 + 补充 4 组）": "2027-01-02 Collection (6 Keyword Groups + 4 Supplementary Groups)",
    "一、具身智能教材（3 本全新 2027-01 新书 + 1 本通识备案）": "I. Embodied Intelligence Textbooks (3 New January 2027 Books + 1 General-Reading Entry)",
    "二、系统建模与仿真（2 本全新垂直工具教材）": "II. System Modeling and Simulation (2 New Domain-Specific Tool Textbooks)",
    "三、平行智能 ACP（今日 0 新增，ACP 教材数仍为 0）": "III. Parallel Intelligence and ACP (0 New Today; ACP Textbook Count Still 0)",
    "四、数字孪生教育（1 本全新西门子认证教材 + 2 条课程运行数据更新）": "IV. Digital Twin Education (1 New Siemens-Certified Textbook + 2 Course Operation Data Updates)",
    "五、人形机器人建模仿真与仿真平台（1 个 NVIDIA 开放框架 + 4 个基准/世界模型仿真器 + 1 条国标细则）": "V. Humanoid Robot Modeling, Simulation and Platforms (1 NVIDIA Open Framework + 4 Benchmarks/World-Model Simulators + 1 National Standard Detail)",
    "六、认知架构 / 具身认知（1 本全新 forthcoming 剑桥大学出版社权威专著）": "VI. Cognitive Architecture / Embodied Cognition (1 New Forthcoming Cambridge University Press Monograph)",
    "外部生态资源映射补充（2027-01-02 素材采集）": "Supplementary External Ecosystem Resource Mapping (2027-01-02 Collection)",
}


def translate(text):
    """Translate a label/community name. Untranslated strings are marked but
    never block graph generation, so daily corpus growth cannot break CI."""
    if text in LABEL_EN:
        return LABEL_EN[text], "translated"
    return text, "untranslated"


def collect_missing(g):
    labels = {n.get("label", "") for n in g["nodes"]}
    comms = {n.get("community_name", "") for n in g["nodes"] if n.get("community_name")}
    return sorted(s for s in labels | comms if s and s not in LABEL_EN)


def check_coverage(g, strict=True):
    strings = {n.get("label", "") for n in g["nodes"]} | {
        n.get("community_name", "") for n in g["nodes"] if n.get("community_name")}
    missing = collect_missing(g)
    print(f"Translatable strings: {len(strings - {''})}; dictionary entries: {len(LABEL_EN)}")
    if missing:
        print(f"UNTRANSLATED ({len(missing)}) -- contributions welcome:")
        for s in missing:
            print("  -", s)
        if strict:
            return False
        print("Coverage: partial (non-strict mode: generation continues).")
        return True
    print("Coverage: 100% - every label and community name has an English entry.")
    return True


def build_en(g):
    en = json.loads(json.dumps(g))  # deep copy
    untranslated = 0
    for n in en["nodes"]:
        label = n.get("label", "")
        cn = n.get("community_name", "")
        label_en, lstatus = translate(label)
        n["label"] = label_en
        n["norm_label"] = label_en.lower()
        if cn:
            cn_en, cstatus = translate(cn)
            n["community_name"] = cn_en
            if cstatus == "untranslated":
                n["translation_status"] = "partial"
        if lstatus == "untranslated":
            n["translation_status"] = "untranslated"
            untranslated += 1
        n["label_zh"] = label  # keep original for bilingual traceability
        if cn:
            n["community_name_zh"] = cn
    en["graph"] = dict(en.get("graph", {}))
    en["graph"]["language"] = "en"
    en["graph"]["translation_source"] = "scripts/translate_graph.py"
    total = len(en["nodes"])
    en["graph"]["translated_nodes"] = total - untranslated
    en["graph"]["total_nodes"] = total
    return en


def write_gaps(g):
    """Write I18N_GAPS.md -- an open call for translation contributions."""
    missing = collect_missing(g)
    path = os.path.join(BASE_DIR, "I18N_GAPS.md")
    lines = [
        "# 待译标签 / Translation Gaps",
        "",
        "这些节点标签尚未英译。欢迎通过 PR 在 `scripts/translate_graph.py` 的",
        "`LABEL_EN` 字典中补充条目 —— 这是一个很好的首次贡献入口。",
        "",
        "These labels have no English translation yet. Add them to `LABEL_EN`",
        "in `scripts/translate_graph.py` via a PR — a great first contribution.",
        "",
    ]
    if missing:
        lines += [f"共 {len(missing)} 条 / {len(missing)} entries:", ""]
        lines += [f"- `{s}`" for s in missing]
    else:
        lines += ["当前无缺口 / No gaps — 100% covered ✅"]
    lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {path} ({len(missing)} gaps)")


def main():
    with open(ZH_PATH, "r", encoding="utf-8") as f:
        g = json.load(f)
    if "--check" in sys.argv:
        sys.exit(0 if check_coverage(g, strict=True) else 1)
    en = build_en(g)
    ok = check_coverage(g, strict=False)
    with open(EN_PATH, "w", encoding="utf-8") as f:
        json.dump(en, f, ensure_ascii=False, indent=2)
    write_gaps(g)
    print(f"Wrote {EN_PATH} ({len(en['nodes'])} nodes, {len(en['links'])} links); coverage_ok={ok}")


if __name__ == "__main__":
    main()

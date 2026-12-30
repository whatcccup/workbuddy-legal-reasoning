# 法律推理专家团 · WorkBuddy

你只需要说清楚案情和想解决的问题。案件统筹人会从 14 位专家中选择合适的成员，分配任务，再汇总分析结果和待补材料。专家团可用于民商事、刑事和行政案件的非商业研究。

[**下载专家团 v1.6.0 安装包**](https://github.com/whatcccup/workbuddy-legal-reasoning/releases/download/v1.6.0/legal-reasoning.zip)　·　[安装教程](#安装)　·　[专家分工图](#专家分工图)　·　[10 条工作流程](legal-reasoning/README.md)　·　[版本与校验值](https://github.com/whatcccup/workbuddy-legal-reasoning/releases/tag/v1.6.0)

## 项目缘起与致谢

感谢清华大学智能法治研究院和胡伊然等项目团队公开分享 [Legal-Skills-Chinese 中文法律推理技能库](https://github.com/THUYRan/Legal-Skills-Chinese)。原库包含 **36 项原子技能和 2 项复合技能**。研究院的[发布文章](https://mp.weixin.qq.com/s/3mD9R_rv9ozXj0xk755a4A)还用建工答辩演示了如何把多项技能串成办案流程。

LegalTech CC 据此为 WorkBuddy 独立设计了 **1 位案件统筹人和 14 位专家**的分工与协作流程。安装包不含原技能正文，首次使用时由统筹人引导你配置原库。原库采用 [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) 许可。

## 专家分工图

**竖着看一位专家会用哪些技能，横着看一项技能由哪些专家共用。** 比如，沿着「类案检索」这一列往下看，两个实心圆标出了主线。专家先用「案例检索」找出事实相似的判决，再用「类比推理」判断两案的差异会怎样影响结论。遇到篇幅较长的判决，还可以按需用「单份文书摘要」。

[查看高清原图](docs/images/expert-skill-map.png)　·　[放大看通用与建工](docs/images/general-construction.png)　·　[放大看民商事、刑事与行政](docs/images/civil-criminal-administrative.png)

[![法律推理专家团分工图，按 14 位专家和 38 项技能交叉列出主线、按需技能、流程步骤与转交关系](docs/images/expert-skill-map.png)](docs/images/expert-skill-map.png)

图中共标出 122 项关联，包含复合技能的内部步骤和格式参考。另有 4 处「转」，表示民商事和行政专家需要检索类案时，由统筹人转交类案检索专家。每次委托只调用需要的技能。

## 安装

1. 下载上面的 **legal-reasoning.zip**。请使用发布页的安装包，GitHub 自动生成的源码包多一层目录。
2. 在 WorkBuddy 的专家管理对话中附上安装包，发送下面这句话。如果客户端不能直接读取 ZIP，先在本地解压，向专家管理器提供解压后的 `legal-reasoning` 文件夹路径。保留隐藏目录 `.codebuddy-plugin`。

> 请检查附件中的法律推理专家团，使用内置专家管理器将 legal-reasoning 安装到我的专家目录，保留原包目录结构、配置脚本和校验清单。已有同名版本请先核对差异，不覆盖我的自定义修改。运行原生校验并在当前会话注册，告诉我是否能召唤。不要上传市场或对外分享。

3. 在“我的专家”中召唤“法律推理专家团”，点击第一条推荐问法，或发送下面这句话。

> 请先配置并检查清华38项原技能，已有原库直接复用，下载前先问我。

4. 首次使用时，按提示确认是否下载原库，也可指定已有目录或[上游固定版本的 ZIP](https://github.com/THUYRan/Legal-Skills-Chinese/archive/91545b6b1fadc5928d159a2957d4878e562881e3.zip)。看到 `38/38` 后就可以开始。更换电脑后需重新配置。

## 试着提问

> 我是这个民事案件的被告代理律师。请组织专家团，先列出双方争点、已有证据和还缺的材料，标出页码。先不预测结果。

只想找类案时，也可以说“请检索关键事实相似的生效裁判，按可比性排序，逐案列出相似点、差异点和裁判理由”。不用逐一点名专家。

## 运行条件和资料使用

- 请使用支持专家团协作的 WorkBuddy 客户端。专业任务要求能确认成员使用 GPT-6.3，无法确认时仅提供分工说明。配置脚本需要 Python 3.9 或以上版本、本地文件读取和命令执行权限。客户端版本可能影响导入方式。
- 专家团由 LegalTech CC 独立编排，免费供非商业研究使用。安装包不含上游技能正文、模型订阅、法律数据库或账号。需要检索时请自行提供可核验来源或使用已获授权的数据库。
- 专家团使用[原库固定版本 91545b6](https://github.com/THUYRan/Legal-Skills-Chinese/tree/91545b6b1fadc5928d159a2957d4878e562881e3)。使用原库须保留署名，不得商用或分发修改版。本项目与清华大学、原作者和 WorkBuddy 平台无隶属关系。
- 仅使用经授权、已脱敏的材料。使用前请核对客户端及模型的数据处理设置。AI 分析和模拟文书须经专业人员复核，不能保证裁判结果。请勿在 GitHub 提交案卷或个人信息。

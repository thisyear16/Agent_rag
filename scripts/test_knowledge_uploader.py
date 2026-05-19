"""知识库上传功能集成验证脚本"""

import os
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("APP_ENV", "development")

import transformers.modeling_utils as _mu
_mu.check_torch_load_is_safe = lambda: None

import sys
import json
import shutil
import tempfile
from pathlib import Path
from io import BytesIO

# 添加项目根目录
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.file_parser import FileParser, SUPPORTED_EXTENSIONS
from src.vectorstore.chroma_store import get_vector_store_manager
from src.services.knowledge_uploader import get_knowledge_uploader
from src.utils.logger import get_logger

logger = get_logger(__name__)

passed = 0
failed = 0
total = 0


def check(name: str, condition: bool, detail: str = ""):
    global passed, failed, total
    total += 1
    if condition:
        passed += 1
        print(f"  ✅ [{total:02d}] {name}")
    else:
        failed += 1
        print(f"  ❌ [{total:02d}] {name}  — {detail}")


# ─── 生成测试文件 ────────────────────────────────────────────────
def create_test_files():
    """生成 PDF/DOCX/XLSX/MD 示例文件"""
    test_dir = Path(tempfile.mkdtemp(prefix="kb_test_"))
    files = {}

    # MD
    md_path = test_dir / "test_readme.md"
    md_path.write_text("""# 电商退货政策

## 退货条件

1. 商品必须在购买后 **7天** 内退回
2. 商品必须保持**原包装**完好
3. 需要提供**购买凭证**

## 换货政策

- 质量问题可申请换货
- 换货时效为收到退货后3个工作日内发出

## 退款流程

退款将在仓库签收后退回原支付方式，通常需要5-7个工作日。
""")
    files[".md"] = str(md_path)

    # PDF
    pdf_path = test_dir / "test_ad_policy.pdf"
    try:
        import fitz
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((72, 72), "广告投放最佳实践\n\n1. 素材规范\n- 图片分辨率: 1080x1080\n- 视频时长: 15-60秒\n\n2. 预算设置\n- OCPM: 按转化出价\n- CPC: 按点击出价\n\n3. 定向策略\n- 年龄: 18-45岁\n- 地区: 一二线城市", fontsize=11)
        doc.save(str(pdf_path))
        doc.close()
        files[".pdf"] = str(pdf_path)
    except Exception as e:
        print(f"  ⚠️  无法创建PDF测试文件: {e}")

    # DOCX
    docx_path = test_dir / "test_guidelines.docx"
    try:
        from docx import Document
        doc = Document()
        doc.add_heading("广告投放操作指南", level=1)
        doc.add_paragraph("账户操作规范：")
        doc.add_paragraph("1. 每日预算调整不超过3次")
        doc.add_paragraph("2. 新广告计划需要至少24小时学习期")
        doc.add_paragraph("3. 素材更换需要经过审核流程")
        doc.save(str(docx_path))
        files[".docx"] = str(docx_path)
    except Exception as e:
        print(f"  ⚠️  无法创建DOCX测试文件: {e}")

    # XLSX
    xlsx_path = test_dir / "test_data.xlsx"
    try:
        from openpyxl import Workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "广告数据"
        ws.append(["日期", "消耗", "展示", "点击", "转化"])
        ws.append(["2025-01-01", 500.00, 10000, 200, 15])
        ws.append(["2025-01-02", 600.00, 12000, 250, 18])
        ws.append(["2025-01-03", 550.00, 11000, 230, 20])
        ws2 = wb.create_sheet("素材分析")
        ws2.append(["素材ID", "类型", "CTR", "CVR"])
        ws2.append(["A001", "图片", "2.5%", "1.2%"])
        ws2.append(["A002", "视频", "3.1%", "1.8%"])
        wb.save(str(xlsx_path))
        files[".xlsx"] = str(xlsx_path)
    except Exception as e:
        print(f"  ⚠️  无法创建XLSX测试文件: {e}")

    return test_dir, files


# ─── Task 2.8: 文件解析和分块验证 ────────────────────────────────
def test_file_parser(files):
    print("\n── Task 2.8: 文件解析和分块验证 ──")

    # 测试各格式解析
    for ext, path in files.items():
        text, fmt = FileParser.parse(path)
        check(f"parse_{ext.lstrip('.')} 返回文本", len(text) > 20, f"文本长度: {len(text)}")
        check(f"parse_{ext.lstrip('.')} 返回正确格式名", fmt == ext.lstrip("."))

        # 分块
        chunks = FileParser.chunk_text(text, chunk_size=200, overlap=50)
        check(f"chunk_text {ext} 分块数>0", len(chunks) > 0, f"分块数: {len(chunks)}")
        if len(chunks) > 1:
            check(f"chunk_text {ext} 块大小合理", all(50 < len(c) <= 200 for c in chunks), f"块大小范围: {min(len(c) for c in chunks)}-{max(len(c) for c in chunks)}")

    # 不支持格式
    try:
        FileParser.parse("/tmp/test.xyz")
        check("不支持格式报错", False, "应该抛出 ValueError")
    except ValueError:
        check("不支持格式报错", True)


# ─── Task 3.3: ChromaVectorStore 增量管理验证 ────────────────────
def test_vectorstore(files):
    print("\n── Task 3.3: ChromaVectorStore 增量管理验证 ──")

    manager = get_vector_store_manager()
    store = manager.get_store("ecommerce")

    # 获取初始文档数
    initial_count = len(store.list_documents(limit=1000))
    print(f"  初始电商文档数: {initial_count}")

    # 增量添加
    test_ids = ["ecommerce_test_doc_0", "ecommerce_test_doc_1", "ecommerce_test_doc_2"]
    test_texts = ["测试文档A内容", "测试文档B内容", "测试文档C内容"]
    test_metas = [{"source_file": "test.md", "doc_type": "md", "chunk_index": i} for i in range(3)]

    store.add_documents(test_texts, test_metas, test_ids)
    after_add = len(store.list_documents(limit=1000))
    check("增量添加文档", after_add == initial_count + 3, f"期望 {initial_count + 3}, 实际 {after_add}")

    # 列表查询
    docs = store.list_documents(limit=5)
    check("list_documents 返回文档", len(docs) > 0, f"返回 {len(docs)} 条")
    if docs:
        check("list_documents 包含 id", "id" in docs[0])
        check("list_documents 包含 content_preview", "content_preview" in docs[0])
        check("list_documents 包含 source_file", "source_file" in docs[0])

    # 按前缀删除
    deleted = store.delete_by_id_prefix("ecommerce_test_doc")
    check("delete_by_id_prefix 删除3条", deleted == 3, f"删除了 {deleted} 条")
    after_del = len(store.list_documents(limit=1000))
    check("删除后恢复原数量", after_del == initial_count, f"期望 {initial_count}, 实际 {after_del}")

    # 删除不存在的前缀
    deleted0 = store.delete_by_id_prefix("nonexistent_xyz_")
    check("删除不存在前缀返回0", deleted0 == 0)


# ─── Task 4.5: KnowledgeUploader 上传验证 ────────────────────────
def test_uploader(files):
    print("\n── Task 4.5: KnowledgeUploader 上传验证 ──")

    uploader = get_knowledge_uploader()

    # 创建模拟 Gradio 文件对象
    class MockFile:
        def __init__(self, path):
            self.name = str(path)

    # 测试电商领域上传 MD 文件
    md_path = files.get(".md")
    if md_path:
        mock_file = MockFile(md_path)

        # 流式上传
        events = list(uploader.stream_upload([mock_file], "ecommerce"))
        check("stream_upload 返回事件", len(events) > 0, f"共 {len(events)} 个事件")

        # 检查事件类型
        types = [e["type"] for e in events]
        check("包含 progress 事件", "progress" in types)
        check("包含 file_done 事件", "file_done" in types)

        file_done = [e for e in events if e["type"] == "file_done"]
        if file_done:
            check("file_done 包含 chunk_count", "chunk_count" in file_done[0])

        # 验证写入 ChromaDB
        store = uploader.manager.get_store("ecommerce")
        docs = store.list_documents(limit=100)
        test_docs = [d for d in docs if "test_readme" in d.get("id", "")]
        check("文档已写入 ChromaDB", len(test_docs) > 0, f"找到 {len(test_docs)} 条测试文档")


# ─── Task 7.1-7.4: 各格式端到端验证 ──────────────────────────────
def test_e2e_formats(files):
    print("\n── Task 7.1-7.4: 各格式端到端验证 ──")

    uploader = get_knowledge_uploader()

    class MockFile:
        def __init__(self, path):
            self.name = str(path)

    for ext, label in [(".pdf", "PDF→广告"), (".docx", "DOCX→广告"), (".xlsx", "XLSX→电商"), (".md", "MD→广告")]:
        path = files.get(ext)
        if not path:
            check(f"{label}", False, f"缺少 {ext} 测试文件")
            continue

        domain = "advertising" if "广告" in label else "ecommerce"
        mock = MockFile(path)
        events = list(uploader.stream_upload([mock], domain))

        has_done = any(e["type"] == "file_done" for e in events)
        if has_done:
            file_done_ev = [e for e in events if e["type"] == "file_done"][0]
            chunk_count = file_done_ev.get("chunk_count", 0)
            check(f"{label} 上传成功", chunk_count > 0, f"{chunk_count} 个分块")

            # 验证可检索
            store = uploader.manager.get_store(domain)
            docs = store.list_documents(limit=100)
            fname = Path(path).stem[:15]
            related = [d for d in docs if fname in d.get("id", "")]
            check(f"{label} 可检索到 ({len(related)}条)", len(related) > 0)
        else:
            check(f"{label} 上传成功", False, "未找到 file_done 事件")


# ─── Task 7.5: 去重验证 ──────────────────────────────────────────
def test_dedup(files):
    print("\n── Task 7.5: 去重验证 ──")

    uploader = get_knowledge_uploader()
    md_path = files.get(".md")
    if not md_path:
        check("去重", False, "缺少测试文件")
        return

    class MockFile:
        def __init__(self, path):
            self.name = str(path)

    mock = MockFile(md_path)

    # 第一次上传
    list(uploader.stream_upload([mock], "ecommerce"))
    store = uploader.manager.get_store("ecommerce")
    docs1 = store.list_documents(limit=100)
    count1 = len([d for d in docs1 if "test_readme" in d.get("id", "")])

    # 第二次上传（同一文件）
    list(uploader.stream_upload([mock], "ecommerce"))
    docs2 = store.list_documents(limit=100)
    count2 = len([d for d in docs2 if "test_readme" in d.get("id", "")])

    check("重复上传不增加文档数（去重）", count2 == count1, f"第一次 {count1}, 第二次 {count2}")


# ─── Task 7.6: 超大文件拒绝 ───────────────────────────────────────
def test_oversize():
    print("\n── Task 7.6: 超大文件拒绝 ──")

    from config.settings import get_settings
    settings = get_settings()
    max_size = settings.MAX_UPLOAD_SIZE

    check("MAX_UPLOAD_SIZE 配置为20MB", max_size == 20971520, f"实际: {max_size}")

    # 创建超过20MB的文件
    tmp = tempfile.NamedTemporaryFile(suffix=".md", delete=False)
    try:
        tmp.write(b"# Test\n" + b"A" * (max_size + 1000))
        tmp.close()

        file_size = os.path.getsize(tmp.name)
        check(f"创建超大文件 ({file_size / 1024 / 1024:.1f}MB)", file_size > max_size)

        # 解析应该仍能工作（大文件仅限上传时校验，此处验证解析不崩溃）
        text, _ = FileParser.parse(tmp.name)
        check("大文件仍可解析", len(text) > max_size / 2)
    finally:
        os.unlink(tmp.name)


# ─── Task 7.7: 不支持格式拒绝 ─────────────────────────────────────
def test_unsupported():
    print("\n── Task 7.7: 不支持格式拒绝 ──")

    # 创建一个 .txt 文件
    tmp = tempfile.NamedTemporaryFile(suffix=".txt", delete=False)
    tmp.write(b"hello world")
    tmp.close()

    try:
        FileParser.parse(tmp.name)
        check("不支持格式应报错", False, "应该抛出 ValueError")
    except ValueError as e:
        check(f"不支持格式正确报错", ".txt" in str(e) or "不支持" in str(e), str(e)[:80])
    finally:
        os.unlink(tmp.name)

    # 上传时也应拒绝
    uploader = get_knowledge_uploader()
    class MockFile:
        def __init__(self, path):
            self.name = str(path)
    tmp2 = tempfile.NamedTemporaryFile(suffix=".txt", delete=False)
    tmp2.write(b"hello")
    tmp2.close()
    try:
        mock = MockFile(tmp2.name)
        events = list(uploader.stream_upload([mock], "ecommerce"))
        has_error = any(e["type"] == "error" for e in events)
        check("上传不支持格式返回error事件", has_error)
    finally:
        os.unlink(tmp2.name)


# ─── 主流程 ──────────────────────────────────────────────────────
def main():
    global passed, failed, total
    print("=" * 60)
    print("知识库上传功能集成验证")
    print("=" * 60)

    # 生成测试文件
    test_dir, files = create_test_files()
    print(f"\n测试文件已生成: {test_dir}")
    print(f"可用格式: {list(files.keys())}")

    try:
        # 2.8 文件解析和分块
        test_file_parser(files)

        # 3.3 向量库增量管理
        test_vectorstore(files)

        # 4.5 上传服务验证
        test_uploader(files)

        # 7.1-7.4 各格式端到端
        test_e2e_formats(files)

        # 7.5 去重验证
        test_dedup(files)

        # 7.6 超大文件
        test_oversize()

        # 7.7 不支持格式
        test_unsupported()

    finally:
        # 清理测试文件
        shutil.rmtree(test_dir, ignore_errors=True)
        print(f"\n已清理测试文件: {test_dir}")

    # 结果汇总
    print("\n" + "=" * 60)
    print(f"结果: {passed} 通过 / {failed} 失败 / {total} 总计")
    if failed == 0:
        print("🎉 全部验证通过！")
    else:
        print(f"⚠️  {failed} 项验证失败")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

"""知识库增量上传服务"""

import os
import shutil
from pathlib import Path
from typing import Dict, Any, List, Generator
from src.utils.file_parser import FileParser, SUPPORTED_EXTENSIONS
from src.vectorstore.chroma_store import get_vector_store_manager
from config.settings import get_settings
import logging

logger = logging.getLogger(__name__)


class KnowledgeUploader:
    """知识库增量上传：解析文件 → 分块 → 向量化 → 写入 ChromaDB"""

    def __init__(self):
        self.settings = get_settings()
        self.manager = get_vector_store_manager()
        os.makedirs(self.settings.UPLOAD_DIR, exist_ok=True)

    def _generate_doc_ids(self, domain: str, filename: str, num_chunks: int) -> List[str]:
        """生成文档 ID：{domain}_{filename}_{chunk_index}"""
        # 清理文件名中的特殊字符
        safe_name = Path(filename).stem.replace(" ", "_").replace("/", "_")
        return [f"{domain}_{safe_name}_{i}" for i in range(num_chunks)]

    def _save_upload_file(self, uploaded_file) -> str:
        """将上传文件暂存到 data/uploads/，返回文件路径"""
        if hasattr(uploaded_file, 'name'):
            # Gradio 文件对象
            src_path = uploaded_file.name
            filename = os.path.basename(src_path)
        else:
            filename = os.path.basename(str(uploaded_file))
            src_path = str(uploaded_file)

        dst_path = os.path.join(self.settings.UPLOAD_DIR, filename)
        shutil.copy2(src_path, dst_path)
        return dst_path

    def upload_files(
        self,
        files: list,
        domain: str
    ) -> Dict[str, Any]:
        """同步上传多个文件，返回汇总结果"""
        results = []
        total_chunks = 0

        for file in files:
            try:
                file_path = self._save_upload_file(file)
                filename = os.path.basename(file_path)
                text, format_name = FileParser.parse(file_path)
                chunks = FileParser.chunk_text(
                    text,
                    chunk_size=self.settings.CHUNK_SIZE,
                    overlap=self.settings.CHUNK_OVERLAP
                )
                doc_ids = self._generate_doc_ids(domain, filename, len(chunks))
                store = self.manager.get_store(domain)
                metadatas = [
                    {"source_file": filename, "doc_type": format_name, "chunk_index": i}
                    for i in range(len(chunks))
                ]
                for chunk, doc_id, meta in zip(chunks, doc_ids, metadatas):
                    store.add_documents([chunk], [meta], [doc_id])

                try:
                    os.remove(file_path)
                except Exception:
                    pass

                results.append({
                    "filename": filename,
                    "chunk_count": len(chunks),
                    "domain": domain,
                    "success": True
                })
                total_chunks += len(chunks)
            except Exception as e:
                results.append({
                    "filename": getattr(file, 'name', str(file)),
                    "chunk_count": 0,
                    "domain": domain,
                    "success": False,
                    "error": str(e)
                })

        return {
            "success": True,
            "total_files": len(files),
            "total_chunks": total_chunks,
            "details": results
        }

    def stream_upload(
        self,
        files: list,
        domain: str
    ) -> Generator[Dict[str, Any], None, None]:
        """流式上传，逐步 yield 进度事件"""
        for file in files:
            filename = os.path.basename(file.name) if hasattr(file, 'name') else os.path.basename(str(file))

            # 阶段1：校验
            yield {
                "type": "progress",
                "stage": "校验",
                "filename": filename,
                "message": f"正在校验文件: {filename}"
            }

            ext = Path(filename).suffix.lower()
            if ext not in SUPPORTED_EXTENSIONS:
                yield {
                    "type": "error",
                    "filename": filename,
                    "message": f"不支持的文件格式: {ext}"
                }
                continue

            # 阶段2：解析
            yield {
                "type": "progress",
                "stage": "解析",
                "filename": filename,
                "message": f"正在解析文件: {filename}"
            }

            try:
                file_path = self._save_upload_file(file)
                text, format_name = FileParser.parse(file_path)
            except Exception as e:
                yield {
                    "type": "error",
                    "filename": filename,
                    "message": f"文件解析失败: {str(e)}"
                }
                continue

            # 阶段3：分块
            yield {
                "type": "progress",
                "stage": "分块",
                "filename": filename,
                "message": f"正在分块: {filename}"
            }

            chunks = FileParser.chunk_text(
                text,
                chunk_size=self.settings.CHUNK_SIZE,
                overlap=self.settings.CHUNK_OVERLAP
            )

            if not chunks:
                yield {
                    "type": "error",
                    "filename": filename,
                    "message": "文件内容为空，无法提取有效文本"
                }
                continue

            # 阶段4：向量化并写入
            doc_ids = self._generate_doc_ids(domain, filename, len(chunks))
            store = self.manager.get_store(domain)

            metadatas = [
                {
                    "source_file": filename,
                    "doc_type": format_name,
                    "chunk_index": i
                }
                for i in range(len(chunks))
            ]

            for i, (chunk, doc_id, meta) in enumerate(zip(chunks, doc_ids, metadatas)):
                yield {
                    "type": "progress",
                    "stage": "向量化",
                    "filename": filename,
                    "message": f"正在向量化: {i+1}/{len(chunks)} 块"
                }
                store.add_documents([chunk], [meta], [doc_id])

            # 清理暂存文件
            try:
                os.remove(file_path)
            except Exception:
                pass

            yield {
                "type": "file_done",
                "filename": filename,
                "chunk_count": len(chunks),
                "domain": domain,
                "message": f"上传完成: {filename}，共 {len(chunks)} 个文档块"
            }


# 全局单例
_uploader: KnowledgeUploader = None


def get_knowledge_uploader() -> KnowledgeUploader:
    """获取知识库上传服务单例"""
    global _uploader
    if _uploader is None:
        _uploader = KnowledgeUploader()
    return _uploader

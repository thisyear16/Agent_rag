from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from src.api.schemas import (
    QueryRequest,
    QueryResponse,
    HealthResponse,
    VectorStoreStats,
    UploadResponse
)
from src.graph.workflow import get_workflow
from src.vectorstore.chroma_store import get_vector_store_manager
from src.services.knowledge_uploader import get_knowledge_uploader
from src.utils.logger import get_logger
import uuid
from datetime import datetime

logger = get_logger(__name__)

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    处理用户查询
    """
    try:
        # 生成session_id（如果未提供）
        session_id = request.session_id or f"session_{uuid.uuid4().hex[:16]}"

        logger.info(f"Processing query: {request.query[:100]}... (session: {session_id})")

        # 获取工作流并执行
        workflow = get_workflow()
        result = workflow.run(
            query=request.query,
            session_id=session_id
        )

        # 构建响应
        response = QueryResponse(
            query=result['query'],
            response=result['response'],
            agent_type=result.get('agent_type', ''),
            intent=result.get('intent', ''),
            intent_confidence=result.get('intent_confidence', 0.0),
            retrieved_docs=result.get('retrieved_docs', []),
            metadata=result.get('metadata', {}),
            error=result.get('error')
        )

        logger.info(f"Query processed successfully (session: {session_id})")
        return response

    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    健康检查
    """
    return HealthResponse(
        status="healthy",
        version="1.0.0"
    )


@router.get("/stats/vectorstore", response_model=VectorStoreStats)
async def get_vectorstore_stats():
    """
    获取向量库统计信息
    """
    try:
        manager = get_vector_store_manager()

        ecommerce_stats = manager.ecommerce_store.get_collection_stats()
        advertising_stats = manager.advertising_store.get_collection_stats()

        return VectorStoreStats(
            ecommerce=ecommerce_stats,
            advertising=advertising_stats
        )

    except Exception as e:
        logger.error(f"Error getting vectorstore stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/knowledge/upload", response_model=UploadResponse)
async def upload_knowledge(
    files: list[UploadFile] = File(...),
    domain: str = Form(...)
):
    """上传知识文件到向量库"""
    if domain not in ("ecommerce", "advertising"):
        raise HTTPException(status_code=400, detail="无效的领域参数，仅支持 ecommerce 或 advertising")

    try:
        uploader = get_knowledge_uploader()

        # 暂存上传文件
        import tempfile, shutil, os
        temp_files = []
        for upload_file in files:
            suffix = os.path.splitext(upload_file.filename)[1]
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix, dir=uploader.settings.UPLOAD_DIR) as tmp:
                shutil.copyfileobj(upload_file.file, tmp)
                tmp.name  # 路径
                temp_files.append(type('File', (), {'name': tmp.name})())

        result = uploader.upload_files(temp_files, domain)

        # 清理临时文件
        for f in temp_files:
            try:
                os.remove(f.name)
            except Exception:
                pass

        return UploadResponse(**result)

    except Exception as e:
        logger.error(f"Error uploading knowledge: {e}")
        raise HTTPException(status_code=500, detail=str(e))
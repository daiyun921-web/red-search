import os
import asyncio
from typing import Optional, Dict, Any
from pathlib import Path
import mimetypes

# 文档解析相关库
try:
    import PyPDF2
    from docx import Document
    import pandas as pd
except ImportError:
    PyPDF2 = None
    Document = None
    pd = None

class DocumentParser:
    """文档解析器"""
    
    def __init__(self):
        self.supported_formats = {
            '.pdf': self._parse_pdf,
            '.docx': self._parse_docx,
            '.doc': self._parse_doc,
            '.txt': self._parse_txt,
            '.md': self._parse_markdown,
            '.xlsx': self._parse_excel,
            '.xls': self._parse_excel,
            '.csv': self._parse_csv
        }
    
    async def parse_document(self, file_path: str) -> str:
        """解析文档并返回文本内容"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext not in self.supported_formats:
            raise ValueError(f"不支持的文件格式: {file_ext}")
        
        try:
            parser_func = self.supported_formats[file_ext]
            content = await parser_func(file_path)
            return content
        except Exception as e:
            raise Exception(f"文档解析失败: {str(e)}")
    
    async def _parse_pdf(self, file_path: str) -> str:
        """解析PDF文件"""
        if PyPDF2 is None:
            raise ImportError("请安装PyPDF2库: pip install PyPDF2")
        
        content = []
        
        def extract_pdf_text():
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text.strip():
                        content.append(text)
        
        # 在线程池中执行，避免阻塞
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, extract_pdf_text)
        
        return '\n'.join(content)
    
    async def _parse_docx(self, file_path: str) -> str:
        """解析DOCX文件"""
        if Document is None:
            raise ImportError("请安装python-docx库: pip install python-docx")
        
        content = []
        
        def extract_docx_text():
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    content.append(paragraph.text)
            
            # 提取表格内容
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        content.append(' | '.join(row_text))
        
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, extract_docx_text)
        
        return '\n'.join(content)
    
    async def _parse_doc(self, file_path: str) -> str:
        """解析DOC文件（旧版Word格式）"""
        # DOC格式解析比较复杂，这里提供一个简化版本
        # 实际项目中可能需要使用python-docx2txt或其他库
        try:
            import docx2txt
            
            def extract_doc_text():
                return docx2txt.process(file_path)
            
            loop = asyncio.get_event_loop()
            content = await loop.run_in_executor(None, extract_doc_text)
            return content
        except ImportError:
            raise ImportError("请安装docx2txt库: pip install docx2txt")
    
    async def _parse_txt(self, file_path: str) -> str:
        """解析TXT文件"""
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    return file.read()
            except UnicodeDecodeError:
                continue
        
        raise ValueError("无法确定文件编码")
    
    async def _parse_markdown(self, file_path: str) -> str:
        """解析Markdown文件"""
        return await self._parse_txt(file_path)
    
    async def _parse_excel(self, file_path: str) -> str:
        """解析Excel文件"""
        if pd is None:
            raise ImportError("请安装pandas库: pip install pandas openpyxl")
        
        def extract_excel_text():
            content = []
            
            # 读取所有工作表
            excel_file = pd.ExcelFile(file_path)
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                
                # 添加工作表名称
                content.append(f"=== {sheet_name} ===")
                
                # 添加列标题
                if not df.empty:
                    headers = ' | '.join(str(col) for col in df.columns)
                    content.append(headers)
                    
                    # 添加数据行（限制行数避免内容过长）
                    for idx, row in df.head(100).iterrows():
                        row_text = ' | '.join(str(val) for val in row.values if pd.notna(val))
                        if row_text.strip():
                            content.append(row_text)
            
            return '\n'.join(content)
        
        loop = asyncio.get_event_loop()
        content = await loop.run_in_executor(None, extract_excel_text)
        return content
    
    async def _parse_csv(self, file_path: str) -> str:
        """解析CSV文件"""
        if pd is None:
            raise ImportError("请安装pandas库: pip install pandas")
        
        def extract_csv_text():
            content = []
            
            # 尝试不同的编码
            encodings = ['utf-8', 'gbk', 'gb2312']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue
            
            if df is None:
                raise ValueError("无法读取CSV文件")
            
            # 添加列标题
            if not df.empty:
                headers = ' | '.join(str(col) for col in df.columns)
                content.append(headers)
                
                # 添加数据行（限制行数）
                for idx, row in df.head(100).iterrows():
                    row_text = ' | '.join(str(val) for val in row.values if pd.notna(val))
                    if row_text.strip():
                        content.append(row_text)
            
            return '\n'.join(content)
        
        loop = asyncio.get_event_loop()
        content = await loop.run_in_executor(None, extract_csv_text)
        return content
    
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """获取文件信息"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        file_stat = os.stat(file_path)
        file_ext = Path(file_path).suffix.lower()
        
        # 获取MIME类型
        mime_type, _ = mimetypes.guess_type(file_path)
        
        return {
            'file_name': os.path.basename(file_path),
            'file_size': file_stat.st_size,
            'file_extension': file_ext,
            'mime_type': mime_type,
            'is_supported': file_ext in self.supported_formats,
            'created_time': file_stat.st_ctime,
            'modified_time': file_stat.st_mtime
        }
    
    def is_supported_format(self, file_path: str) -> bool:
        """检查是否支持该文件格式"""
        file_ext = Path(file_path).suffix.lower()
        return file_ext in self.supported_formats
    
    async def extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """提取文档元数据"""
        file_info = self.get_file_info(file_path)
        file_ext = file_info['file_extension']
        
        metadata = {
            'basic_info': file_info,
            'content_info': {}
        }
        
        try:
            if file_ext == '.pdf' and PyPDF2 is not None:
                metadata['content_info'] = await self._extract_pdf_metadata(file_path)
            elif file_ext == '.docx' and Document is not None:
                metadata['content_info'] = await self._extract_docx_metadata(file_path)
            elif file_ext in ['.xlsx', '.xls'] and pd is not None:
                metadata['content_info'] = await self._extract_excel_metadata(file_path)
        except Exception as e:
            metadata['content_info']['error'] = str(e)
        
        return metadata
    
    async def _extract_pdf_metadata(self, file_path: str) -> Dict[str, Any]:
        """提取PDF元数据"""
        def extract_metadata():
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                metadata = {
                    'page_count': len(pdf_reader.pages),
                    'title': None,
                    'author': None,
                    'subject': None,
                    'creator': None
                }
                
                if pdf_reader.metadata:
                    metadata.update({
                        'title': pdf_reader.metadata.get('/Title'),
                        'author': pdf_reader.metadata.get('/Author'),
                        'subject': pdf_reader.metadata.get('/Subject'),
                        'creator': pdf_reader.metadata.get('/Creator')
                    })
                
                return metadata
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, extract_metadata)
    
    async def _extract_docx_metadata(self, file_path: str) -> Dict[str, Any]:
        """提取DOCX元数据"""
        def extract_metadata():
            doc = Document(file_path)
            
            metadata = {
                'paragraph_count': len(doc.paragraphs),
                'table_count': len(doc.tables),
                'title': None,
                'author': None,
                'subject': None
            }
            
            if doc.core_properties:
                metadata.update({
                    'title': doc.core_properties.title,
                    'author': doc.core_properties.author,
                    'subject': doc.core_properties.subject,
                    'created': doc.core_properties.created,
                    'modified': doc.core_properties.modified
                })
            
            return metadata
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, extract_metadata)
    
    async def _extract_excel_metadata(self, file_path: str) -> Dict[str, Any]:
        """提取Excel元数据"""
        def extract_metadata():
            excel_file = pd.ExcelFile(file_path)
            
            metadata = {
                'sheet_count': len(excel_file.sheet_names),
                'sheet_names': excel_file.sheet_names,
                'sheets_info': {}
            }
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                metadata['sheets_info'][sheet_name] = {
                    'row_count': len(df),
                    'column_count': len(df.columns),
                    'columns': list(df.columns)
                }
            
            return metadata
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, extract_metadata)
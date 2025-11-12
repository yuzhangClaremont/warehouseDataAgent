from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime
from typing import List, Dict, Any
import os

class PDFReporter:
    """PDF 报告生成器"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()
    
    def _setup_styles(self):
        """设置自定义样式"""
        # 检查样式是否已存在，避免重复添加
        if 'Title' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='Title',
                parent=self.styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=1  # 居中
            ))
        
        if 'Subtitle' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='Subtitle',
                parent=self.styles['Normal'],
                fontSize=12,
                textColor=colors.gray,
                alignment=1
            ))
        
        if 'TableTitle' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='TableTitle',
                parent=self.styles['Heading2'],
                fontSize=14,
                spaceAfter=10
            ))
    
    def generate_report(self, query: str, results: List[Dict], output_path: str) -> str:
        """
        生成 PDF 报告
        
        Args:
            query: 原始查询
            results: 查询结果
            output_path: 输出文件路径
            
        Returns:
            生成的 PDF 文件路径
        """
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
        
        # 创建 PDF 文档
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        story = []
        
        # 添加标题
        title = Paragraph("仓库数据报告", self.styles['Title'])
        story.append(title)
        
        # 添加副标题（查询内容）
        subtitle = Paragraph(f"查询: {query}", self.styles['Subtitle'])
        story.append(subtitle)
        
        # 添加生成时间
        timestamp = Paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                             self.styles['Subtitle'])
        story.append(timestamp)
        
        story.append(Spacer(1, 20))
        
        # 添加结果统计
        if results:
            stats = Paragraph(f"查询结果: 共 {len(results)} 条记录", self.styles['Normal'])
            story.append(stats)
            story.append(Spacer(1, 10))
            
            # 添加数据表格
            self._add_data_table(story, results)
        else:
            no_data = Paragraph("未找到匹配的数据", self.styles['Normal'])
            story.append(no_data)
        
        # 生成 PDF
        doc.build(story)
        
        return output_path
    
    def _add_data_table(self, story: List, results: List[Dict]) -> None:
        """添加数据表格到报告"""
        if not results:
            return
        
        # 获取表头
        headers = list(results[0].keys())
        
        # 准备表格数据
        table_data = [headers]
        
        for row in results:
            table_row = []
            for header in headers:
                value = row.get(header, '')
                # 处理不同类型的数据
                if isinstance(value, (int, float)):
                    table_row.append(str(value))
                elif isinstance(value, str):
                    # 截断过长的字符串
                    table_row.append(value[:50] + '...' if len(value) > 50 else value)
                else:
                    table_row.append(str(value))
            table_data.append(table_row)
        
        # 创建表格
        table = Table(table_data, repeatRows=1)
        
        # 设置表格样式
        table.setStyle(TableStyle([
            # 表头样式
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E86AB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # 数据行样式
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8F9FA')),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            
            # 网格线
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#DEE2E6')),
            
            # 交替行背景色
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8F9FA')])
        ]))
        
        # 添加表格标题
        table_title = Paragraph("查询结果数据", self.styles['TableTitle'])
        story.append(table_title)
        story.append(table)
    
    def generate_summary_report(self, query_results: Dict[str, Any], output_path: str) -> str:
        """
        生成汇总报告（包含多个查询结果）
        
        Args:
            query_results: 查询结果字典
            output_path: 输出文件路径
            
        Returns:
            生成的 PDF 文件路径
        """
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        story = []
        
        # 添加主标题
        title = Paragraph("仓库数据汇总报告", self.styles['Title'])
        story.append(title)
        
        # 添加生成时间
        timestamp = Paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                             self.styles['Subtitle'])
        story.append(timestamp)
        
        story.append(Spacer(1, 20))
        
        # 添加每个查询的结果
        for query, results in query_results.items():
            if isinstance(results, dict) and 'data' in results:
                data = results['data']
                query_text = results.get('query', query)
            else:
                data = results
                query_text = query
            
            # 添加查询标题
            query_title = Paragraph(f"查询: {query_text}", self.styles['TableTitle'])
            story.append(query_title)
            
            # 添加结果统计
            if data:
                stats = Paragraph(f"结果数量: {len(data)} 条", self.styles['Normal'])
                story.append(stats)
                
                # 添加简化的数据表格（只显示前5行）
                if len(data) > 0:
                    self._add_simple_table(story, data[:5])
                    
                    if len(data) > 5:
                        more_text = Paragraph(f"... 还有 {len(data) - 5} 条记录", self.styles['Normal'])
                        story.append(more_text)
            else:
                no_data = Paragraph("未找到匹配的数据", self.styles['Normal'])
                story.append(no_data)
            
            story.append(Spacer(1, 15))
        
        # 生成 PDF
        doc.build(story)
        
        return output_path
    
    def _add_simple_table(self, story: List, data: List[Dict]) -> None:
        """添加简化表格（用于汇总报告）"""
        if not data:
            return
        
        headers = list(data[0].keys())
        
        # 准备表格数据（只显示前3列，如果列太多）
        if len(headers) > 5:
            headers = headers[:5]
            headers.append('...')
        
        table_data = [headers]
        
        for row in data:
            table_row = []
            for i, header in enumerate(headers):
                if header == '...':
                    table_row.append('...')
                else:
                    value = row.get(header, '')
                    table_row.append(str(value)[:20] + '...' if len(str(value)) > 20 else str(value))
            table_data.append(table_row)
        
        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6C757D')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8F9FA')),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#DEE2E6'))
        ]))
        
        story.append(table)
#!/usr/bin/env python3
"""
간단한 PDF 목차 추출기 - PyMuPDF 내장 기능 사용
FastAPI와 연동하여 사용
"""

import fitz  # PyMuPDF
import re
from pathlib import Path
from typing import List, Optional, Tuple
from dataclasses import dataclass

@dataclass
class ContentsEntry:
    """목차 항목"""
    chapter_number: Optional[str]
    title: str
    page_number: int
    level: int
    line_text: str

def extract_toc_from_pdf(pdf_path):
    """
    PDF 파일에서 목차(Table of Contents)를 추출하여 반환합니다.

    :param pdf_path: PDF 파일의 경로 (문자열)
    :return: ContentsEntry 리스트 (실패 시 빈 리스트)
    """
    entries = []
    try:
        print(f"📖 PDF 파일 열기: {pdf_path}")
        
        # PDF 문서를 엽니다.
        doc = fitz.open(pdf_path)
        
        # 문서의 목차를 가져옵니다.
        # fitz.get_toc()는 [레벨, 제목, 페이지 번호] 형식의 리스트를 반환합니다.
        toc = doc.get_toc()

        if not toc:
            print(f"PDF 파일 '{pdf_path}'에 목차가 없습니다.")
            doc.close()
            return []
        
        print(f"✅ {len(toc)}개의 목차 항목 발견")
        
        for level, title, page_num in toc:
            # 챕터 번호 추출
            chapter_number = _extract_chapter_number(title)
            
            # 제목 정리 (챕터 번호 제거)
            clean_title = _clean_title(title, chapter_number)
            
            entry = ContentsEntry(
                chapter_number=chapter_number,
                title=clean_title,
                page_number=page_num,
                level=level,
                line_text=f"{'  ' * (level-1)}- {title} (페이지: {page_num})"
            )
            entries.append(entry)
            print(f"  📄 레벨{level}: {chapter_number or 'N/A'} | {clean_title} | p.{page_num}")
            
        doc.close()
        print(f"🎯 총 {len(entries)}개 목차 항목 추출 완료")
        return entries

    except FileNotFoundError:
        print(f"오류: 파일 경로를 찾을 수 없습니다: '{pdf_path}'")
        return []
    except Exception as e:
        print(f"오류: 목차를 추출하는 중 문제가 발생했습니다: {e}")
        return []

def _extract_chapter_number(title: str) -> Optional[str]:
    """제목에서 챕터 번호 추출"""
    # 패턴: "6 Power controller (PWR)" → "6"
    match = re.match(r'^(\d+(?:\.\d+)*)\s+', title.strip())
    if match:
        return match.group(1)
    return None

def _clean_title(title: str, chapter_number: Optional[str]) -> str:
    """제목에서 챕터 번호를 제거하고 정리"""
    if chapter_number:
        # 챕터 번호 제거
        clean_title = title.replace(chapter_number, '', 1).strip()
    else:
        clean_title = title.strip()
    return clean_title

class ContentsAnalyzer:
    """목차 분석기 - 기존 FastAPI와의 호환성을 위해 유지"""
    
    def __init__(self):
        pass
    
    def analyze_pdf(self, pdf_path: Path) -> List[ContentsEntry]:
        """PDF 분석 - extract_toc_from_pdf 함수를 사용"""
        return extract_toc_from_pdf(str(pdf_path))
    
    def find_chapter_by_keyword(self, pdf_path: Path, keyword: str) -> Tuple[Optional[ContentsEntry], List[ContentsEntry], int, int]:
        """키워드로 챕터 검색"""
        try:
            # 목차 추출
            entries = self.analyze_pdf(pdf_path)
            
            if not entries:
                return None, [], 0, 0
            
            print(f"🔍 '{keyword}' 키워드로 챕터 검색 중...")
            
            keyword_lower = keyword.lower().strip()
            
            # 키워드 변형들
            search_variants = [
                keyword_lower,
                keyword_lower.replace('(', '').replace(')', '').strip(),
                keyword_lower.replace(' ', '').strip()
            ]
            
            found_chapter = None
            
            # 메인 챕터 검색
            for entry in entries:
                entry_text = entry.title.lower()
                
                for variant in search_variants:
                    if variant in entry_text:
                        found_chapter = entry
                        print(f"✅ 챕터 발견: {entry.chapter_number} {entry.title} (p.{entry.page_number})")
                        break
                
                if found_chapter:
                    break
            
            if not found_chapter:
                print(f"❌ '{keyword}' 키워드와 일치하는 챕터를 찾을 수 없습니다")
                return None, [], 0, 0
            
            # 하위 챕터들 찾기
            subentries = self._find_subchapters(entries, found_chapter)
            
            # 페이지 범위 계산
            start_page = found_chapter.page_number
            end_page = self._calculate_end_page(entries, found_chapter)
            
            print(f"📊 페이지 범위: {start_page}-{end_page}")
            print(f"📚 하위 챕터: {len(subentries)}개")
            
            return found_chapter, subentries, start_page, end_page
            
        except Exception as e:
            print(f"❌ 챕터 검색 오류: {e}")
            return None, [], 0, 0
    
    def _find_subchapters(self, entries: List[ContentsEntry], main_chapter: ContentsEntry) -> List[ContentsEntry]:
        """메인 챕터의 하위 챕터들 찾기"""
        if not main_chapter.chapter_number:
            return []
        
        main_num = main_chapter.chapter_number
        subentries = []
        
        # 같은 메인 챕터 번호로 시작하는 하위 항목들
        for entry in entries:
            if (entry.chapter_number and 
                entry.chapter_number.startswith(f"{main_num}.") and
                entry.level > main_chapter.level):
                subentries.append(entry)
        
        return subentries
    
    def _calculate_end_page(self, entries: List[ContentsEntry], current_chapter: ContentsEntry) -> int:
        """챕터의 끝 페이지 계산"""
        start_page = current_chapter.page_number
        
        # 같은 레벨의 다음 챕터 찾기
        for entry in entries:
            if (entry.page_number > start_page and 
                entry.level <= current_chapter.level):
                return entry.page_number - 1
        
        # 다음 챕터가 없으면 기본값으로 40페이지 추가
        return start_page + 40

def extract_page_content(pdf_path: str, page_number: int) -> str:
    """
    PDF의 지정된 페이지에서 텍스트를 추출하여 반환
    
    :param pdf_path: PDF 파일 경로
    :param page_number: 페이지 번호 (1부터 시작)
    :return: 해당 페이지의 텍스트 내용
    """
    try:
        print(f"📖 페이지 {page_number} 내용 추출 중...")
        
        doc = fitz.open(pdf_path)
        total_pages = doc.page_count
        
        # 페이지 번호 유효성 검사
        if page_number < 1 or page_number > total_pages:
            doc.close()
            return f"오류: 페이지 번호가 범위를 벗어났습니다. (1-{total_pages})"
        
        # 해당 페이지 텍스트 추출 (0-based index)
        page = doc[page_number - 1]
        text = page.get_text()
        
        doc.close()
        
        if not text.strip():
            return f"페이지 {page_number}에 텍스트 내용이 없습니다."
        
        # 텍스트 정리
        cleaned_text = _clean_text_content(text)
        
        print(f"✅ 페이지 {page_number} 내용 추출 완료")
        return cleaned_text
        
    except Exception as e:
        print(f"❌ 페이지 내용 추출 오류: {e}")
        return f"오류: 페이지 내용을 추출할 수 없습니다: {str(e)}"

def extract_chapter_range_content(pdf_path: str, start_page: int, end_page: int, title: str = "") -> str:
    """
    PDF의 지정된 페이지 범위에서 모든 텍스트를 추출하여 반환
    
    :param pdf_path: PDF 파일 경로
    :param start_page: 시작 페이지 번호 (1부터 시작)
    :param end_page: 끝 페이지 번호 (포함)
    :param title: 챕터 제목
    :return: 해당 페이지 범위의 모든 텍스트 내용
    """
    try:
        print(f"📖 챕터 '{title}' 페이지 범위 {start_page}-{end_page} 내용 추출 중...")
        
        doc = fitz.open(pdf_path)
        total_pages = doc.page_count
        
        # 페이지 번호 유효성 검사
        if start_page < 1 or start_page > total_pages or end_page < 1 or end_page > total_pages:
            doc.close()
            return f"오류: 페이지 번호가 범위를 벗어났습니다. (1-{total_pages})"
        
        if start_page > end_page:
            doc.close()
            return f"오류: 시작 페이지({start_page})가 끝 페이지({end_page})보다 큽니다."
        
        all_content = []
        
        # 지정된 범위의 모든 페이지에서 텍스트 추출
        for page_num in range(start_page, end_page + 1):
            page = doc[page_num - 1]  # 0-based index
            text = page.get_text()
            
            if text.strip():
                # 페이지 헤더 추가
                page_header = f"\n{'='*60}\n페이지 {page_num}\n{'='*60}\n"
                cleaned_text = _clean_text_content(text)
                all_content.append(page_header + cleaned_text)
                print(f"  ✅ 페이지 {page_num} 추출 완료")
            else:
                print(f"  ⚠️ 페이지 {page_num}에 텍스트 없음")
        
        doc.close()
        
        if not all_content:
            return f"챕터 '{title}'의 페이지 범위 {start_page}-{end_page}에 텍스트 내용이 없습니다."
        
        # 챕터 타이틀과 전체 내용 결합
        chapter_header = f"""
{'#'*80}
챕터: {title}
페이지 범위: {start_page} - {end_page}
총 페이지: {end_page - start_page + 1}개
{'#'*80}
"""
        
        final_content = chapter_header + '\n'.join(all_content)
        
        print(f"✅ 챕터 '{title}' 전체 내용 추출 완료 ({len(all_content)}페이지)")
        return final_content
        
    except Exception as e:
        print(f"❌ 챕터 범위 내용 추출 오류: {e}")
        return f"오류: 챕터 내용을 추출할 수 없습니다: {str(e)}"

def _clean_text_content(text: str) -> str:
    """텍스트 내용을 정리하여 가독성을 높임"""
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        if line and len(line) > 2:  # 너무 짧은 줄 제외
            cleaned_lines.append(line)
    
    return '\n\n'.join(cleaned_lines)

# 테스트용 함수
if __name__ == '__main__':
    # 예시 PDF 파일 경로를 여기에 입력하세요.
    example_pdf_path = "rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf"
    
    table_of_contents = extract_toc_from_pdf(example_pdf_path)

    if table_of_contents:
        print("--- PDF 목차 ---")
        for i, entry in enumerate(table_of_contents[:10]):  # 처음 10개만 표시
            print(f"{i+1:2d}. 레벨{entry.level}: {entry.chapter_number or 'N/A'} | {entry.title} | p.{entry.page_number}")
    
        # 검색 테스트
        analyzer = ContentsAnalyzer()
        chapter, subs, start, end = analyzer.find_chapter_by_keyword(Path(example_pdf_path), "Power control")
        if chapter:
            print(f"\n검색 결과: {chapter.title} (p.{start}-{end})")
            for sub in subs[:3]:
                print(f"  - {sub.chapter_number} {sub.title}")
#!/usr/bin/env python3
"""
Resume Markdown to PDF Converter

A professional resume converter that transforms Markdown resumes into 
beautifully formatted PDF files with elegant styling.

Usage:
    python resume_to_pdf.py <input.md> [output.pdf]
    
Example:
    python resume_to_pdf.py output/<company>_<position>/resume.md
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# Try to import markdown, install if not available
try:
    import markdown
except ImportError:
    print("Installing markdown library...")
    try:
        # Try standard pip install first
        subprocess.check_call([sys.executable, "-m", "pip", "install", "markdown", "-q"])
    except subprocess.CalledProcessError:
        # If failed due to externally-managed-environment, try --user or --break-system-packages
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", "markdown", "-q"])
        except subprocess.CalledProcessError:
            # Last resort: break system packages (common on newer macOS/Linux)
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--break-system-packages", "markdown", "-q"])
    import markdown


# Professional Resume CSS Template
RESUME_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;600;700&family=Noto+Serif+SC:wght@400;500;600;700&display=swap');

:root {
    --primary-color: #1e3a5f;
    --accent-color: #2563eb;
    --accent-light: #3b82f6;
    --text-primary: #1f2937;
    --text-secondary: #374151;
    --text-light: #6b7280;
    --border-color: #e5e7eb;
    --background-light: #f8fafc;
    --background-accent: linear-gradient(135deg, #f0f7ff 0%, #e0f2fe 100%);
    --shadow-sm: 0 1px 2px rgba(0,0,0,0.05);
    --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.1);
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

@page {
    size: A4;
    margin: 12mm 15mm 12mm 15mm;
}

body {
    font-family: 'Noto Sans SC', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    font-size: 10.5pt;
    line-height: 1.65;
    color: var(--text-primary);
    background: #fff;
    padding: 0;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}

/* ========== HEADER SECTION ========== */
/* New structured header */
.resume-header {
    text-align: center;
    padding-bottom: 16px;
    margin-bottom: 18px;
    border-bottom: 3px solid var(--primary-color);
}

.resume-title {
    font-size: 26pt;
    font-weight: 700;
    color: var(--primary-color);
    font-family: 'Noto Serif SC', Georgia, serif;
    letter-spacing: 8px;
    margin-bottom: 12px;
}

.resume-name {
    font-size: 16pt;
    font-weight: 600;
    color: var(--text-primary);
    letter-spacing: 2px;
    margin-bottom: 8px;
}

.resume-contact {
    font-size: 10.5pt;
    color: var(--text-secondary);
    letter-spacing: 0.5px;
}

/* Center tag format - backward compatibility */
center:first-of-type {
    font-size: 26pt !important;
    font-weight: 700;
    color: var(--primary-color);
    font-family: 'Noto Serif SC', Georgia, serif;
    letter-spacing: 6px;
    margin-bottom: 10px;
    padding-top: 5px;
    display: block;
}

/* Center tag - Contact Info */
center:nth-of-type(2) {
    font-size: 10.5pt;
    color: var(--text-secondary);
    letter-spacing: 0.5px;
    margin-bottom: 18px;
    padding-bottom: 16px;
    border-bottom: 3px solid var(--primary-color);
    display: block;
    background: linear-gradient(to bottom, transparent, var(--background-light));
    padding-top: 8px;
}

/* ========== HORIZONTAL RULES ========== */
hr {
    border: none;
    height: 1px;
    background: linear-gradient(to right, transparent, var(--border-color) 20%, var(--border-color) 80%, transparent);
    margin: 16px 0;
}

/* First HR after header - make it invisible */
center + hr {
    display: none;
}

/* ========== SECTION HEADERS (H2) ========== */
h2 {
    font-size: 12.5pt;
    font-weight: 600;
    color: var(--primary-color);
    border-left: 4px solid var(--accent-color);
    padding: 6px 0 6px 14px;
    margin: 18px 0 12px 0;
    letter-spacing: 1.5px;
    position: relative;
    background: linear-gradient(to right, var(--background-light), transparent);
}

h2::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 0;
    width: 100%;
    height: 1px;
    background: linear-gradient(to right, var(--accent-color) 0%, var(--accent-light) 30%, transparent 100%);
}

/* ========== SUBSECTION HEADERS (H3) ========== */
h3 {
    font-size: 11pt;
    font-weight: 600;
    color: var(--text-primary);
    margin: 12px 0 5px 0;
    padding-left: 16px;
    position: relative;
}

h3::before {
    content: '▸';
    position: absolute;
    left: 0;
    color: var(--accent-color);
    font-size: 10pt;
}

/* ========== TEXT ELEMENTS ========== */
strong {
    font-weight: 600;
    color: var(--text-primary);
}

p {
    margin: 6px 0;
    text-align: justify;
    color: var(--text-secondary);
}

/* Time periods - styled as tags */
h3 + p > strong:first-child {
    display: inline-block;
    padding: 2px 10px;
    background: var(--background-light);
    border: 1px solid var(--border-color);
    border-radius: 4px;
    color: var(--accent-color);
    font-size: 9pt;
    font-weight: 500;
    margin-right: 8px;
}

/* ========== LISTS ========== */
ul, ol {
    margin: 6px 0 6px 24px;
    padding-left: 0;
}

li {
    margin: 4px 0;
    color: var(--text-secondary);
    position: relative;
    padding-left: 4px;
}

li::marker {
    color: var(--accent-color);
    font-size: 0.9em;
}

li strong {
    color: var(--primary-color);
    font-weight: 600;
}

/* ========== CORE COMPETENCIES SECTION ========== */
/* Detect 核心能力 section and style differently */
h2#_2 + ul,
h2:has(+ ul):first-of-type + ul {
    list-style: none;
    margin: 10px 0;
    padding: 14px 18px;
    background: var(--background-accent);
    border-radius: 8px;
    border: 1px solid #dbeafe;
    box-shadow: var(--shadow-sm);
}

h2#_2 + ul li,
h2:has(+ ul):first-of-type + ul li {
    padding: 6px 0;
    margin: 0;
    border-bottom: 1px dashed var(--border-color);
}

h2#_2 + ul li:last-child,
h2:has(+ ul):first-of-type + ul li:last-child {
    border-bottom: none;
}

h2#_2 + ul li strong,
h2:has(+ ul):first-of-type + ul li strong {
    color: var(--primary-color);
    font-weight: 600;
    display: inline-block;
    min-width: 120px;
}

/* ========== TABLES ========== */
table {
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0;
    font-size: 9.5pt;
    border-radius: 6px;
    overflow: hidden;
    box-shadow: var(--shadow-sm);
}

th {
    background: linear-gradient(135deg, var(--primary-color), #2d4a6f);
    color: white;
    font-weight: 500;
    text-align: left;
    padding: 10px 14px;
    font-size: 9.5pt;
}

td {
    padding: 9px 14px;
    border-bottom: 1px solid var(--border-color);
    color: var(--text-secondary);
    background: white;
}

tr:nth-child(even) td {
    background: var(--background-light);
}

td strong {
    color: var(--primary-color);
}

/* ========== TECHNICAL STACK ========== */
p:last-of-type:has(> strong:first-child) {
    font-size: 9.5pt;
    color: var(--text-light);
    background: var(--background-light);
    padding: 6px 12px;
    border-radius: 4px;
    margin-top: 6px;
    border-left: 3px solid var(--accent-light);
}

/* ========== INLINE CODE ========== */
code {
    background: var(--background-light);
    padding: 2px 6px;
    border-radius: 3px;
    font-family: 'SF Mono', Monaco, Consolas, monospace;
    font-size: 9pt;
    color: var(--accent-color);
    border: 1px solid var(--border-color);
}

/* ========== LINKS ========== */
a {
    color: var(--accent-color);
    text-decoration: none;
}

a:hover {
    text-decoration: underline;
}

/* ========== EMPHASIS (italic) ========== */
em {
    font-style: italic;
    color: var(--text-light);
}

/* ========== PUBLICATION LIST ========== */
h3#_14 + p + ul li,
h3#_15 + p,
h3#_16 + p {
    font-size: 9.5pt;
    line-height: 1.5;
}

/* ========== FUTURE PLANS (numbered list) ========== */
h2#_19 + p + ol {
    counter-reset: plan-counter;
    list-style: none;
    margin-left: 0;
    padding-left: 0;
}

h2#_19 + p + ol li {
    counter-increment: plan-counter;
    padding: 8px 12px 8px 40px;
    position: relative;
    margin: 6px 0;
    background: var(--background-light);
    border-radius: 6px;
    border-left: 3px solid var(--accent-color);
}

h2#_19 + p + ol li::before {
    content: counter(plan-counter);
    position: absolute;
    left: 10px;
    top: 50%;
    transform: translateY(-50%);
    width: 22px;
    height: 22px;
    background: var(--accent-color);
    color: white;
    border-radius: 50%;
    font-size: 10pt;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: center;
}

/* ========== PRINT OPTIMIZATIONS ========== */
@media print {
    body {
        print-color-adjust: exact;
        -webkit-print-color-adjust: exact;
    }
    
    h2, h3 {
        page-break-after: avoid;
    }
    
    table, ul, ol {
        page-break-inside: avoid;
    }
    
    .page-break {
        page-break-before: always;
    }
}

/* ========== FONT FEATURES ========== */
body {
    font-feature-settings: 'liga' 1, 'kern' 1;
}
"""


def convert_md_to_html(md_content: str, title: str = "个人简历") -> str:
    """Convert Markdown content to styled HTML.
    
    Supports three formats:
    1. Standard Markdown: # Name - Position + ## 联系方式 list
    2. Center with title: <center>个人简历</center> + <center>contact info</center>
    3. Center contact only: <center>Name | Gender | Age | Tel: ...</center>
    """
    
    # Check if content uses standard Markdown format (starts with # heading)
    lines = md_content.strip().split('\n')
    is_standard_md = lines[0].startswith('# ') and '<center>' not in md_content[:500]
    is_center_contact_only = lines[0].strip().startswith('<center>') and '个人简历' not in lines[0]
    
    if is_standard_md:
        # Parse standard Markdown format
        # Extract name from h1 (e.g., "# 张三 - 职位" -> "张三")
        h1_match = re.match(r'^#\s+(.+?)(?:\s*[-–—]\s*.+)?$', lines[0])
        name = h1_match.group(1).strip() if h1_match else "姓名"
        
        # Find and extract contact info section
        contact_info = []
        contact_section_start = -1
        contact_section_end = -1
        
        for i, line in enumerate(lines):
            if line.strip() == '## 联系方式':
                contact_section_start = i
            elif contact_section_start > 0 and line.startswith('## '):
                contact_section_end = i
                break
            elif contact_section_start > 0 and line.startswith('- '):
                # Parse contact item like "- 手机: 12345678"
                item = line[2:].strip()
                if ':' in item or '：' in item:
                    parts = re.split(r'[:：]\s*', item, 1)
                    if len(parts) == 2:
                        key, value = parts
                        if '手机' in key or '电话' in key:
                            contact_info.append(f"📞 {value}")
                        elif '邮箱' in key:
                            contact_info.append(f"📧 {value}")
                        elif '现居' in key or '地址' in key or '城市' in key:
                            contact_info.append(f"📍 {value}")
                        else:
                            contact_info.append(value)
        
        if contact_section_end == -1:
            contact_section_end = len(lines)
        
        # Build new content with header replaced
        new_lines = []
        
        # Add styled header - format: "姓名个人简历"
        new_lines.append('<div class="resume-header">')
        new_lines.append(f'<div class="resume-title">{name}个人简历</div>')
        if contact_info:
            new_lines.append(f'<div class="resume-contact">{" | ".join(contact_info)}</div>')
        new_lines.append('</div>')
        new_lines.append('')
        
        # Skip original h1 and contact section, add rest of content
        skip_until = contact_section_end if contact_section_start > 0 else 1
        for i, line in enumerate(lines):
            if i == 0:  # Skip h1
                continue
            if contact_section_start > 0 and contact_section_start <= i < contact_section_end:
                continue  # Skip contact section
            new_lines.append(line)
        
        md_content = '\n'.join(new_lines)
    
    elif is_center_contact_only:
        # Parse format: <center>Name | Gender | Age | Tel: xxx | Mail: xxx</center>
        # May be single line or multi-line format
        
        # Try to find center tag content (handles both single and multi-line)
        full_content = md_content
        center_match = re.search(r'<center[^>]*>\s*(.+?)\s*</center>', full_content, re.IGNORECASE | re.DOTALL)
        
        if center_match:
            contact_line = center_match.group(1).strip()
            # Remove any newlines within the contact line
            contact_line = re.sub(r'\s*\n\s*', ' ', contact_line)
            parts = [p.strip() for p in contact_line.split('|')]
            
            # First part is usually name
            name = parts[0] if parts else "姓名"
            
            # Parse remaining parts for contact info
            contact_info = []
            for part in parts[1:]:
                part = part.strip()
                if part.startswith('Tel:') or part.startswith('电话:') or part.startswith('手机:'):
                    value = re.sub(r'^(Tel|电话|手机)[：:]\s*', '', part)
                    contact_info.append(f"📞 {value}")
                elif part.startswith('Mail:') or part.startswith('邮箱:') or '@' in part:
                    value = re.sub(r'^(Mail|邮箱)[：:]\s*', '', part)
                    contact_info.append(f"📧 {value}")
                elif '男' == part or '女' == part:
                    contact_info.insert(0, part)  # Gender at front
                elif re.match(r'^\d+岁$', part):
                    continue  # Skip age
                else:
                    # Generic info
                    if part:
                        contact_info.append(part)
            
            # Build new content with proper header
            new_content = []
            new_content.append('<div class="resume-header">')
            new_content.append(f'<div class="resume-title">{name}个人简历</div>')
            if contact_info:
                new_content.append(f'<div class="resume-contact">{" | ".join(contact_info)}</div>')
            new_content.append('</div>')
            new_content.append('')
            
            # Remove the original center block and add rest of content
            # Find end position of center tag
            center_end = center_match.end()
            remaining_content = full_content[center_end:].strip()
            new_content.append(remaining_content)
            
            md_content = '\n'.join(new_content)
    
    # Initialize markdown converter with extensions
    md = markdown.Markdown(extensions=['tables', 'fenced_code', 'toc'])
    html_body = md.convert(md_content)
    
    # Create full HTML document
    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
{RESUME_CSS}
    </style>
</head>
<body>
{html_body}
</body>
</html>
"""
    return html_doc


def html_to_pdf_chrome(html_path: str, pdf_path: str) -> bool:
    """Convert HTML to PDF using Chrome headless with DevTools Protocol."""
    import json
    import socket
    import time
    import urllib.request
    import base64
    
    # Try different Chrome paths for macOS
    chrome_paths = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "google-chrome",
        "chromium",
    ]
    
    chrome_cmd = None
    for path in chrome_paths:
        if os.path.exists(path) or subprocess.run(
            ["which", path], capture_output=True
        ).returncode == 0:
            chrome_cmd = path
            break
    
    if not chrome_cmd:
        return False
    
    # Find an available port
    def find_free_port():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('', 0))
            return s.getsockname()[1]
    
    debug_port = find_free_port()
    
    # Start Chrome with remote debugging
    chrome_process = subprocess.Popen([
        chrome_cmd,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-software-rasterizer",
        "--disable-dev-shm-usage",
        f"--remote-debugging-port={debug_port}",
        "--remote-allow-origins=*",
        f"file://{html_path}",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    try:
        # Wait for Chrome to start
        time.sleep(2)
        
        # Get WebSocket debugger URL
        max_retries = 10
        ws_url = None
        for _ in range(max_retries):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{debug_port}/json") as response:
                    pages = json.loads(response.read().decode())
                    if pages:
                        ws_url = pages[0].get("webSocketDebuggerUrl")
                        break
            except:
                time.sleep(0.5)
        
        if not ws_url:
            # Fallback to simple command line method
            chrome_process.terminate()
            return _html_to_pdf_chrome_simple(chrome_cmd, html_path, pdf_path)
        
        # Use Page.printToPDF via simple HTTP endpoint
        # Send printToPDF command via HTTP
        print_params = {
            "displayHeaderFooter": False,
            "printBackground": True,
            "preferCSSPageSize": True,
            "marginTop": 0,
            "marginBottom": 0,
            "marginLeft": 0,
            "marginRight": 0,
            "paperWidth": 8.27,  # A4 width in inches
            "paperHeight": 11.69,  # A4 height in inches
        }
        
        # Get target ID
        with urllib.request.urlopen(f"http://127.0.0.1:{debug_port}/json") as response:
            pages = json.loads(response.read().decode())
            if not pages:
                chrome_process.terminate()
                return False
            target_id = pages[0]["id"]
        
        # Wait a bit for page to fully render
        time.sleep(1)
        
        # Use CDP HTTP endpoint for printToPDF
        # We need to use WebSocket for this, so let's use a simpler approach
        # Try the newer Chrome headless API with proper flags
        chrome_process.terminate()
        chrome_process.wait()
        
        return _html_to_pdf_chrome_simple(chrome_cmd, html_path, pdf_path)
        
    except Exception as e:
        print(f"Chrome DevTools method failed: {e}")
        chrome_process.terminate()
        return _html_to_pdf_chrome_simple(chrome_cmd, html_path, pdf_path)
    finally:
        try:
            chrome_process.terminate()
            chrome_process.wait(timeout=5)
        except:
            chrome_process.kill()


def _html_to_pdf_chrome_simple(chrome_cmd: str, html_path: str, pdf_path: str) -> bool:
    """Fallback: Convert HTML to PDF using Chrome headless command line."""
    
    # Use newer headless mode with no-pdf-header-footer flag
    cmd = [
        chrome_cmd,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-software-rasterizer",
        "--run-all-compositor-stages-before-draw",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        f"file://{html_path}",
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, timeout=60)
        if result.returncode == 0 and os.path.exists(pdf_path):
            return True
        
        # Try older headless mode if new one fails
        cmd_old = [
            chrome_cmd,
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-software-rasterizer",
            f"--print-to-pdf={pdf_path}",
            "--print-to-pdf-no-header",
            f"file://{html_path}",
        ]
        result = subprocess.run(cmd_old, capture_output=True, timeout=60)
        return result.returncode == 0 and os.path.exists(pdf_path)
        
    except Exception as e:
        print(f"Chrome PDF conversion failed: {e}")
        return False


def html_to_pdf_weasyprint(html_path: str, pdf_path: str) -> bool:
    """Convert HTML to PDF using WeasyPrint (if available)."""
    try:
        from weasyprint import HTML
        HTML(filename=html_path).write_pdf(pdf_path)
        return True
    except ImportError:
        return False
    except Exception as e:
        print(f"WeasyPrint conversion failed: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Convert Markdown resume to beautifully styled PDF",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s resume.md                   # Output to resume.pdf
  %(prog)s resume.md output/resume.pdf # Specify output path
  %(prog)s resume.md --html-only       # Only generate HTML (for preview)
        """
    )
    parser.add_argument("input", help="Input Markdown file path")
    parser.add_argument("output", nargs="?", help="Output PDF file path (optional)")
    parser.add_argument("--html-only", action="store_true", 
                        help="Only generate HTML file, skip PDF conversion")
    parser.add_argument("--keep-html", action="store_true",
                        help="Keep the intermediate HTML file")
    
    args = parser.parse_args()
    
    # Validate input file
    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}")
        sys.exit(1)
    
    # Determine output path
    if args.output:
        output_path = Path(args.output).resolve()
    else:
        output_path = input_path.with_suffix(".pdf")
    
    # Read input markdown
    print(f"📄 Reading: {input_path}")
    with open(input_path, "r", encoding="utf-8") as f:
        md_content = f.read()
    
    # Extract title from first heading
    title_match = re.search(r'^#\s+(.+)$', md_content, re.MULTILINE)
    title = title_match.group(1) if title_match else "个人简历"
    
    # Convert to HTML
    print("🎨 Converting to styled HTML...")
    html_content = convert_md_to_html(md_content, title)
    
    # Create HTML file
    html_path = input_path.with_suffix(".html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"✅ HTML generated: {html_path}")
    
    if args.html_only:
        print("📋 HTML-only mode, skipping PDF conversion")
        return
    
    # Convert to PDF
    print("📑 Converting to PDF...")
    
    # Try Chrome first (better rendering)
    if html_to_pdf_chrome(str(html_path), str(output_path)):
        print(f"✅ PDF generated (Chrome): {output_path}")
    # Fallback to WeasyPrint
    elif html_to_pdf_weasyprint(str(html_path), str(output_path)):
        print(f"✅ PDF generated (WeasyPrint): {output_path}")
    else:
        print("""
⚠️  PDF conversion requires one of:
    - Google Chrome (recommended)
    - WeasyPrint: pip install weasyprint
    
📋 HTML file has been generated. You can:
    1. Open the HTML file in Chrome and print to PDF (Cmd+P)
    2. Install one of the above tools and re-run
        """)
        print(f"📄 HTML file: {html_path}")
        return
    
    # Cleanup HTML unless asked to keep
    if not args.keep_html and os.path.exists(html_path):
        os.remove(html_path)
        print("🧹 Cleaned up intermediate HTML file")


if __name__ == "__main__":
    main()

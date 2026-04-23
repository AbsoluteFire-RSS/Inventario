import csv
import os
from datetime import datetime

class ReportGenerator:
    def export_csv(self, filename, data, headers):
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(data)
            return True, "Exportación a CSV exitosa."
        except Exception as e:
            return False, f"Error exportando CSV: {e}"

    def export_excel(self, filename, data, headers, module_name="INVENTARIO"):
        """
        Exports to 'Excel 2003 XML' format with styling and institutional headers.
        """
        try:
            timestamp = datetime.now().strftime('%d/%m/%Y %H:%M')
            
            xml_content = f"""<?xml version="1.0"?>
            <?mso-application progid="Excel.Sheet"?>
            <Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet"
             xmlns:o="urn:schemas-microsoft-com:office:office"
             xmlns:x="urn:schemas-microsoft-com:office:excel"
             xmlns:ss="urn:schemas-microsoft-com:office:spreadsheet"
             xmlns:html="http://www.w3.org/TR/REC-html40">
             <Styles>
              <Style ss:ID="Title">
               <Alignment ss:Horizontal="Center" ss:Vertical="Center"/>
               <Font ss:Bold="1" ss:Size="14" ss:Color="#7A0026"/>
              </Style>
              <Style ss:ID="Subtitle">
               <Alignment ss:Horizontal="Center" ss:Vertical="Center"/>
               <Font ss:Bold="1" ss:Size="11" ss:Color="#333333"/>
              </Style>
              <Style ss:ID="Header">
               <Font ss:Bold="1" ss:Color="#FFFFFF"/>
               <Interior ss:Color="#7A0026" ss:Pattern="Solid"/>
               <Alignment ss:Horizontal="Center" ss:Vertical="Center"/>
               <Borders>
                <Border ss:Position="Bottom" ss:LineStyle="Continuous" ss:Weight="1"/>
                <Border ss:Position="Left" ss:LineStyle="Continuous" ss:Weight="1"/>
                <Border ss:Position="Right" ss:LineStyle="Continuous" ss:Weight="1"/>
                <Border ss:Position="Top" ss:LineStyle="Continuous" ss:Weight="1"/>
               </Borders>
              </Style>
              <Style ss:ID="Data">
               <Alignment ss:Horizontal="Left" ss:Vertical="Center"/>
               <Borders>
                <Border ss:Position="Bottom" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#CCCCCC"/>
               </Borders>
              </Style>
             </Styles>
             <Worksheet ss:Name="{module_name}">
              <Table>
               <Column ss:Width="60"/>
               <Column ss:Width="100"/>
               <Column ss:Width="100"/>
               <Column ss:Width="100"/>
               <Column ss:Width="120"/>
               <Column ss:Width="120"/>
               
               <Row ss:Height="25">
                <Cell ss:MergeAcross="{len(headers)-1}" ss:StyleID="Title">
                 <Data ss:Type="String">SISTEMA INTEGRAL DE GESTIÓN DE INFRAESTRUCTURA TIC</Data>
                </Cell>
               </Row>
               <Row ss:Height="20">
                <Cell ss:MergeAcross="{len(headers)-1}" ss:StyleID="Subtitle">
                 <Data ss:Type="String">SENIAT - DIVISIÓN DE DISEÑO ESTADÍSTICO - {module_name}</Data>
                </Cell>
               </Row>
               <Row ss:Height="15">
                <Cell ss:MergeAcross="{len(headers)-1}" ss:StyleID="Subtitle">
                 <Data ss:Type="String">Generado el: {timestamp}</Data>
                </Cell>
               </Row>
               <Row/>
               
               <Row ss:Height="20">"""
            
            for h in headers:
                xml_content += f'<Cell ss:StyleID="Header"><Data ss:Type="String">{h}</Data></Cell>'
            xml_content += "</Row>"
            
            for row in data:
                xml_content += "<Row>"
                for cell in row:
                    clean_cell = str(cell).replace("<", "&lt;").replace(">", "&gt;")
                    xml_content += f'<Cell ss:StyleID="Data"><Data ss:Type="String">{clean_cell}</Data></Cell>'
                xml_content += "</Row>"
                
            xml_content += """
              </Table>
             </Worksheet>
            </Workbook>
            """
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(xml_content)
                
            return True, "Exportación a Excel (XML Nativo) exitosa."
        except Exception as e:
            return False, f"Error exportando Excel: {e}"

    def export_pdf(self, filename, data, headers, title="REPORTE DE INVENTARIO"):
        """
        Generates a LANDSCAPE PDF 1.4 file.
        """
        try:
            gen = NativePDFGenerator(filename, orientation="LANDSCAPE")
            
            # Simple Column Width Logic (Landscape = ~750 pts printable width)
            col_width = 750 // len(headers) if headers else 100
            
            def draw_header_on_page():
                gen.add_page()
                # Title Block
                gen.set_font("Helvetica-Bold", 14)
                gen.draw_text(40, 570, "SENIAT - DIVISIÓN DE DISEÑO ESTADÍSTICO Y CONTROL DE CALIDAD")
                gen.set_font("Helvetica-Bold", 12)
                gen.draw_text(40, 550, title)
                gen.set_font("Helvetica", 10)
                gen.draw_text(40, 535, f"Fecha de Emisión: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
                
                # Table Header
                y = 500
                gen.set_font("Helvetica-Bold", 8)
                x = 40
                for h in headers:
                    gen.draw_text(x, y, h[:20]) # Truncate header if too long
                    x += col_width
                return 485

            y = draw_header_on_page()
            
            gen.set_font("Helvetica", 8)
            
            for row in data:
                if y < 40: # Pagination
                    y = draw_header_on_page()
                    gen.set_font("Helvetica", 8) 
                
                x = 40
                for cell in row:
                    val = str(cell)
                    # Clean chars
                    val = val.replace("(", "").replace(")", "").replace("\\", "")
                    if len(val) > 25: val = val[:23] + ".."
                    
                    gen.draw_text(x, y, val)
                    x += col_width
                y -= 15
                
            gen.save()
            return True, "Exportación a PDF (Nativo Horizontal) exitosa."
        except Exception as e:
            return False, f"Error exportando PDF: {e}"
            
    def generate_dashboard_html(self, filename, kpis, charts_data):
        """
        Generates a Visual HTML Report of the Dashboard.
        kpis: dict {"Total Activos": 30, ...}
        charts_data: dict {"status": {data}, "location": {data}}
        """
        try:
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <style>
                    body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f4f4f4; padding: 20px; }}
                    .header {{ text-align: center; color: #7A0026; margin-bottom: 30px; border-bottom: 3px solid #7A0026; padding-bottom: 10px; }}
                    .kpi-container {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
                    .card {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center; }}
                    .card h3 {{ margin: 0; font-size: 14px; color: #666; }}
                    .card .value {{ font-size: 32px; font-weight: bold; color: #333; margin: 10px 0; }}
                    .charts-container {{ display: flex; flex-wrap: wrap; gap: 20px; }}
                    .chart-card {{ flex: 1; min-width: 300px; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
                    @media print {{
                        body {{ background: white; }}
                        .card, .chart-card {{ box-shadow: none; border: 1px solid #ddd; }}
                    }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h2>REPORTE EJECUTIVO - INFRAESTRUCTURA TIC</h2>
                    <p>SENIAT - Generado el {datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
                </div>
                
                <div class="kpi-container">
            """
            
            # KPI Cards
            colors = {"Total Activos": "#2E86DE", "Activos Dañados": "#E74C3C", "En Reparación": "#F39C12", "Usuarios": "#1ABC9C"}
            for label, value in kpis.items():
                color = colors.get(label, "#333")
                html += f"""
                    <div class="card" style="border-top: 4px solid {color}">
                        <h3>{label}</h3>
                        <div class="value" style="color: {color}">{value}</div>
                    </div>
                """
            
            html += """</div><div class="charts-container">"""
            
            # Simple SVG Pie Chart Generator
            def make_svg_pie(data, title):
                if not data: return "<p>No Data</p>"
                total = sum(data.values())
                svg_size = 200
                radius = 80
                cx, cy = 100, 100
                start_angle = 0
                colors = ["#2E86DE", "#E74C3C", "#1ABC9C", "#F1C40F", "#9B59B6"]
                
                svg = f'<h4>{title}</h4><svg width="{svg_size}" height="{svg_size}" viewBox="0 0 200 200" style="display:block; margin:auto;">'
                
                # Legend HTML
                legend = '<div style="margin-top:15px; font-size:12px;">'
                
                import math
                idx = 0
                for label, val in data.items():
                    if val == 0: continue
                    perc = val/total
                    angle = perc * 2 * math.pi
                    
                    # Draw Arc
                    x1 = cx + radius * math.cos(start_angle)
                    y1 = cy + radius * math.sin(start_angle)
                    x2 = cx + radius * math.cos(start_angle + angle)
                    y2 = cy + radius * math.sin(start_angle + angle)
                    
                    large_arc = 1 if angle > math.pi else 0
                    color = colors[idx % len(colors)]
                    
                    path = f"M {cx} {cy} L {x1} {y1} A {radius} {radius} 0 {large_arc} 1 {x2} {y2} Z"
                    svg += f'<path d="{path}" fill="{color}" stroke="white" />'
                    
                    # Legend Item
                    legend += f'<div style="margin-bottom:4px;"><span style="display:inline-block;width:10px;height:10px;background:{color};margin-right:5px;"></span>{label} ({val})</div>'
                    
                    start_angle += angle
                    idx += 1
                    
                svg += '</svg>'
                return svg + legend + '</div>'

            html += f"""<div class="chart-card">{make_svg_pie(charts_data.get('status', {}), "Estado de Activos")}</div>"""
            html += f"""<div class="chart-card">{make_svg_pie(charts_data.get('location', {}), "Distribución por Ubicación")}</div>"""
            
            html += """
                </div>
            </body>
            </html>
            """
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html)
            
            import webbrowser
            webbrowser.open(f'file://{os.path.abspath(filename)}')
            return True, "Reporte Visual generado y abierto en navegador."
        except Exception as e:
            return False, f"Error generando HTML: {e}"

class NativePDFGenerator:
    """
    Mini-Engine for PDF 1.4 writing.
    """
    def __init__(self, filename, orientation="PORTRAIT"):
        self.filename = filename 
        self.pages = []
        self.orientation = orientation
        # Landscape: 792x612, Portrait: 612x792
        self.w, self.h = (792, 612) if orientation == "LANDSCAPE" else (612, 792)
        
    def add_page(self):
        self.current_stream = []
        self.pages.append(self.current_stream)
        
    def set_font(self, name, size):
        f = "/F2" if "Bold" in name else "/F1"
        self.current_stream.append(f"BT {f} {size} Tf ET")
        
    def draw_text(self, x, y, text):
        clean = text.replace("(", "\\(").replace(")", "\\)")
        self.current_stream.append(f"BT 1 0 0 1 {x} {y} Tm ({clean}) Tj ET")
        
    def save(self):
        with open(self.filename, 'wb') as f:
            f.write(b"%PDF-1.4\n")
            offsets = []
            
            def write(s): f.write(s.encode('latin1'))
            def mark(): offsets.append(f.tell())
            def obj(idx): mark(); write(f"{idx} 0 obj\n")
            def endobj(): write("\nendobj\n")
            
            # 1. Catalog
            obj(1)
            write("<< /Type /Catalog /Pages 2 0 R >>")
            endobj()
            
            # 2. Page Root
            # We need children IDs
            # IDs 3,4 reserved for Fonts. Pages start at 5.
            page_ids = [5 + i*2 for i in range(len(self.pages))] # 5, 7, 9... (Streams are 6, 8, 10...)
            refs = " ".join([f"{id} 0 R" for id in page_ids])
            
            obj(2)
            write(f"<< /Type /Pages /Kids [{refs}] /Count {len(page_ids)} >>")
            endobj()
            
            # 3. Font F1 (Helvetica)
            obj(3)
            write("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
            endobj()
            
            # 4. Font F2 (Bold)
            obj(4)
            write("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
            endobj()
            
            # Writes Pages
            curr_id = 5
            for page_stream in self.pages:
                stream_content = "\n".join(page_stream)
                
                # Page Object
                obj(curr_id)
                write(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.w} {self.h}] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {curr_id+1} 0 R >>")
                endobj()
                
                # Content Stream
                obj(curr_id+1)
                write(f"<< /Length {len(stream_content)} >>\nstream\n{stream_content}\nendstream")
                endobj()
                
                curr_id += 2
                
            # XREF
            xref_pos = f.tell()
            write("xref\n")
            write(f"0 {len(offsets)+1}\n")
            write("0000000000 65535 f \n")
            for o in offsets:
                write(f"{o:010} 00000 n \n")
                
            # Trailer
            write("trailer\n")
            write(f"<< /Size {len(offsets)+1} /Root 1 0 R >>\n")
            write("startxref\n")
            write(f"{xref_pos}\n")
            write("%%EOF")

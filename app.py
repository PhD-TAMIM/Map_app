from flask import Flask, render_template, request, send_file
import folium
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from fpdf import FPDF
import os
import time

app = Flask(__name__)

def create_map(lat, lon, radius_m=100):
    zoom = 19
    tiles = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"

    m = folium.Map(location=[lat, lon], zoom_start=zoom, tiles=None, width=800, height=800)
    folium.TileLayer(
        tiles=tiles,
        attr='Esri',
        name='Esri Satellite'
    ).add_to(m)

    folium.Marker([lat, lon], popup="Point ciblé").add_to(m)

    html_file = f"map_{lat}_{lon}.html"
    m.save(html_file)
    return html_file

def html_to_pdf_from_screenshot(html_file, pdf_file):
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--window-size=1000,1400")

    driver = webdriver.Chrome(options=options)
    driver.get(f"file://{os.path.abspath(html_file)}")
    time.sleep(2)

    png_file = pdf_file.replace(".pdf", ".png")
    driver.save_screenshot(png_file)
    driver.quit()

    pdf = FPDF(orientation='P', unit='mm', format='A4')
    pdf.add_page()

    page_w = 210
    page_h = 297
    img_w = 180
    x = (page_w - img_w) / 2
    pdf.image(png_file, x=x, y=20, w=img_w)

    pdf.output(pdf_file)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        code = request.form["code"]
        lat = float(request.form["lat"])
        lon = float(request.form["lon"])

        html_file = create_map(lat, lon)
        pdf_file = f"{code}.pdf"

        html_to_pdf_from_screenshot(html_file, pdf_file)
        return send_file(pdf_file, as_attachment=True)

    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

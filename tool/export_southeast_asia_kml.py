"""Run once inside the QGIS 3.20+ Python Console (Show Editor > Run Script).

Exports source-resolution country polygons, including islands and interior rings.
The existing output KML, if present, is replaced only after validation succeeds.
"""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
import zipfile

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsProject,
    QgsVectorFileWriter,
    QgsVectorLayer,
)


ZIP_PATH = Path(r"C:\Users\Arlan\Downloads\SouthEastAsia Shapefiles.zip")
OUTPUT_DIR = Path(r"C:\Users\Arlan\Downloads\SouthEastAsia Shapefiles")
OUTPUT_PATH = OUTPUT_DIR / "SouthEastAsia_Country_Boundaries.kml"

# Edit this mapping to export a smaller country selection.
COUNTRIES = {
    "BRN": "Brunei",
    "KHM": "Cambodia",
    "IDN": "Indonesia",
    "LAO": "Laos",
    "MYS": "Malaysia",
    "MMR": "Myanmar",
    "PHL": "Philippines",
    "SGP": "Singapore",
    "THA": "Thailand",
    "TLS": "Timor-Leste",
    "VNM": "Vietnam",
}


def load_boundaries() -> QgsVectorLayer:
    if not ZIP_PATH.is_file():
        raise FileNotFoundError(f"Input ZIP does not exist: {ZIP_PATH}")
    with zipfile.ZipFile(ZIP_PATH) as archive:
        shapes = [
            name for name in archive.namelist()
            if name.lower().endswith(".shp") and "__MACOSX" not in name
        ]
        if len(shapes) != 1:
            raise RuntimeError(f"Expected exactly one shapefile, found: {shapes}")
        members = set(archive.namelist())
        for extension in (".dbf", ".shx", ".prj"):
            companion = str(Path(shapes[0]).with_suffix(extension)).replace("\\", "/")
            if companion not in members:
                raise RuntimeError(f"Missing shapefile companion: {companion}")
    # GDAL reads the archive directly: no manual extraction required.
    uri = f"/vsizip/{ZIP_PATH.as_posix()}/{shapes[0]}"
    layer = QgsVectorLayer(uri, "World Bank boundaries", "ogr")
    if not layer.isValid() or not layer.crs().isValid():
        raise RuntimeError("Cannot open the shapefile or determine its CRS.")
    if not {"ISO_A3", "NAM_0"}.issubset(set(layer.fields().names())):
        raise RuntimeError("Expected ISO_A3 and NAM_0 fields are missing.")
    return layer


def select_countries(layer: QgsVectorLayer) -> None:
    counts = Counter()
    selected_ids = []
    for feature in layer.getFeatures():
        code = str(feature["ISO_A3"]).strip()
        if code in COUNTRIES:
            if not feature.hasGeometry() or feature.geometry().isEmpty():
                raise RuntimeError(f"Empty country geometry: {code}")
            counts[code] += 1
            selected_ids.append(feature.id())
    missing = set(COUNTRIES) - set(counts)
    if missing:
        raise RuntimeError(f"Countries missing from source: {sorted(missing)}")
    layer.selectByIds(selected_ids)
    print(f"Selected {len(selected_ids)} source features for {len(counts)} countries.")


def main() -> None:
    if not COUNTRIES:
        raise ValueError("Select at least one country in COUNTRIES.")
    layer = load_boundaries()
    select_countries(layer)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    context = QgsProject.instance().transformContext()
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = "KML"
    options.fileEncoding = "UTF-8"
    options.onlySelectedFeatures = True
    options.datasourceOptions = ["NameField=NAM_0"]
    options.ct = QgsCoordinateTransform(
        layer.crs(), QgsCoordinateReferenceSystem("EPSG:4326"), context
    )
    # No dissolve, clipping, simplification, buffering, or geometry repair.
    with TemporaryDirectory(prefix="sea_kml_", dir=str(OUTPUT_DIR)) as staging:
        temporary_kml = Path(staging) / OUTPUT_PATH.name
        result = QgsVectorFileWriter.writeAsVectorFormatV3(
            layer, str(temporary_kml), context, options
        )
        if result[0] != QgsVectorFileWriter.NoError:
            raise RuntimeError(f"KML export failed: {result}")
        namespace = {"k": "http://www.opengis.net/kml/2.2"}
        placemarks = ET.parse(temporary_kml).findall(".//k:Placemark", namespace)
        if len(placemarks) != layer.selectedFeatureCount():
            raise RuntimeError("Export validation failed: feature count mismatch.")
        if any(not p.findall(".//k:Polygon", namespace) for p in placemarks):
            raise RuntimeError("Export validation failed: missing polygon geometry.")
        temporary_kml.replace(OUTPUT_PATH)
    print(f"SUCCESS: {OUTPUT_PATH}")
    print("Countries: " + ", ".join(COUNTRIES.values()))


main()

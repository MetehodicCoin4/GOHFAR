<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>
<qgis version="3.40.0" styleCategories="Symbology|Labeling" labelsEnabled="1">
  <renderer-v2 type="singleSymbol">
    <symbols>
      <symbol type="fill" name="0">
        <layer class="GeometryGenerator">
          <prop k="SymbolType" v="Line"/>
          <prop k="geometryModifier" v="if(belt_code IN ('N6', 'S6'), difference(boundary($geometry), geom_from_wkt('LINESTRING(-180 -90, -180 90, 180 90, 180 -90, -180 -90)')), boundary($geometry))"/>
          <symbol type="line" name="@0@0">
            <layer class="SimpleLine">
              <prop k="line_color" v="17,17,17,255"/>
              <prop k="line_width" v="0.75"/>
              <prop k="line_width_unit" v="Point"/>
              <prop k="capstyle" v="round"/>
              <prop k="joinstyle" v="round"/>
            </layer>
          </symbol>
        </layer>
      </symbol>
    </symbols>
  </renderer-v2>
  <labeling type="simple">
    <settings>
      <text-style fieldName="zone_id" fontFamily="B612" namedStyle="Regular" fontWeight="50" fontSize="8" fontSizeUnit="Point" textColor="17,17,17,255">
        <text-buffer bufferDraw="1" bufferSize="1" bufferSizeUnits="Point" bufferColor="255,255,255,255" bufferNoFill="1"/>
      </text-style>
      <placement placement="1" centroidInside="1" fitInPolygonOnly="1" priority="5"/>
      <rendering obstacle="0"/>
    </settings>
  </labeling>
  <layerGeometryType>2</layerGeometryType>
</qgis>
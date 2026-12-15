<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>
<qgis version="3.40.0" styleCategories="Symbology|Labeling" labelsEnabled="1">
  <renderer-v2 type="singleSymbol">
    <symbols>
      <symbol type="fill" name="0">
        <layer class="GeometryGenerator">
          <prop k="SymbolType" v="Line"/>
          <prop k="geometryModifier" v="if(belt_code IN ('N6', 'S6'), difference(boundary($geometry), geom_from_wkt('LINESTRING(-180 -90, -180 90, 180 90, 180 -90, -180 -90)')), with_variable('x', if(side = 'W', lon_east, lon_west), difference(boundary($geometry), make_line(make_point(@x, -90), make_point(@x, 90)))))"/>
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
        <layer class="GeometryGenerator">
          <prop k="SymbolType" v="Line"/>
          <prop k="geometryModifier" v="if(belt_code IN ('N6', 'S6'), NULL, with_variable('x', if(side = 'W', lon_east, lon_west), intersection(boundary($geometry), make_line(make_point(@x, -90), make_point(@x, 90)))))"/>
          <symbol type="line" name="@0@1">
            <layer class="SimpleLine">
              <prop k="line_color" v="106,106,106,255"/>
              <prop k="line_width" v="0.75"/>
              <prop k="line_width_unit" v="Point"/>
              <prop k="capstyle" v="flat"/>
              <prop k="use_custom_dash" v="1"/>
              <prop k="customdash" v="8;4"/>
              <prop k="customdash_unit" v="Point"/>
            </layer>
          </symbol>
        </layer>
      </symbol>
    </symbols>
  </renderer-v2>
  <labeling type="simple">
    <settings>
      <text-style fieldName="half_id" fontFamily="B612" namedStyle="Regular" fontWeight="50" fontSize="7" fontSizeUnit="Point" textColor="17,17,17,255">
        <text-buffer bufferDraw="1" bufferSize="1" bufferSizeUnits="Point" bufferColor="255,255,255,255" bufferNoFill="1"/>
      </text-style>
      <placement placement="1" centroidInside="1" fitInPolygonOnly="1" priority="5"/>
      <rendering obstacle="0"/>
    </settings>
  </labeling>
  <layerGeometryType>2</layerGeometryType>
</qgis>
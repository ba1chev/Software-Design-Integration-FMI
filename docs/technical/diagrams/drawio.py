"""Small builder of draw.io diagrams with AWS icons, so the diagrams of the technical
documentation are laid out on an exact grid and regenerated from code."""

from xml.sax.saxutils import escape

FONT = "fontFamily=Helvetica;"
INK = "#232F3E"

# Colours of the AWS icon categories
COMPUTE, DATABASE, NETWORK, STORAGE = "#ED7100", "#C925D1", "#8C4FFF", "#7AA116"
SECURITY, MANAGEMENT, ML = "#DD344C", "#E7157B", "#01A88D"
DOCKER, TERRAFORM, GREY = "#1D63ED", "#7B42BC", "#7D8998"


class Diagram:
    def __init__(self, name: str) -> None:
        self.name = name
        self.cells: list[str] = []
        self.count = 0

    def _id(self) -> str:
        self.count += 1
        return f"n{self.count}"

    def _vertex(self, value: str, style: str, x: float, y: float, w: float,
            h: float) -> str:
        cid = self._id()
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(value, {chr(34): "&quot;"})}" '
            f'style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>'
            "</mxCell>"
        )
        return cid

    def text(self, value: str, x: float, y: float, w: float = 900, h: float = 40,
            size: int = 14, bold: bool = False, color: str = INK) -> str:
        style = (f"text;html=1;align=left;verticalAlign=middle;fontSize={size};"
                 f"fontColor={color};fontStyle={1 if bold else 0};{FONT}")
        return self._vertex(value, style, x, y, w, h)

    def box(self, value: str, x: float, y: float, w: float, h: float,
            stroke: str = "#5A6B86", fill: str = "none", dashed: bool = False,
            size: int = 15, bold: bool = True, color: str = INK,
            rounded: bool = True) -> str:
        style = (f"rounded={int(rounded)};arcSize=2;absoluteArcSize=1;whiteSpace=wrap;html=1;"
                 f"fillColor={fill};strokeColor={stroke};dashed={int(dashed)};"
                 f"verticalAlign=top;align=left;spacingLeft=14;spacingTop=8;"
                 f"fontSize={size};fontStyle={1 if bold else 0};fontColor={color};{FONT}")
        return self._vertex(value, style, x, y, w, h)

    def group(self, value: str, icon: str, x: float, y: float, w: float, h: float,
            stroke: str, fill: str = "none", color: str | None = None,
            dashed: bool = False) -> str:
        style = (f"points=[];outlineConnect=0;html=1;whiteSpace=wrap;fontSize=14;"
                 f"fontStyle=0;container=0;pointerEvents=0;collapsible=0;"
                 f"shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.{icon};"
                 f"strokeColor={stroke};fillColor={fill};verticalAlign=top;align=left;"
                 f"spacingLeft=30;fontColor={color or stroke};dashed={int(dashed)};{FONT}")
        return self._vertex(value, style, x, y, w, h)

    def icon(self, value: str, name: str, x: float, y: float, color: str,
            size: float = 72, resource: bool = True, label: str = "bottom") -> str:
        place = {
            "bottom": "verticalLabelPosition=bottom;verticalAlign=top;align=center;",
            "top": "verticalLabelPosition=top;verticalAlign=bottom;align=center;",
            "right": "labelPosition=right;verticalLabelPosition=middle;align=left;"
                     "verticalAlign=middle;spacingLeft=6;"
        }[label]
        shape = (f"shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{name};"
                 f"fillColor={color};strokeColor=#ffffff;"
                 if resource else
                 f"shape=mxgraph.aws4.{name};fillColor={color};strokeColor=none;"
                 "pointerEvents=1;")
        style = (f"sketch=0;outlineConnect=0;html=1;aspect=fixed;fontSize=14;"
                 f"fontColor={INK};{place}{shape}{FONT}")
        return self._vertex(value, style, x, y, size, size)

    def edge(self, source: str, target: str, value: str = "",
            points: list[tuple[float, float]] | None = None, kind: str = "request",
            exit: tuple[float, float] | None = None,
            entry: tuple[float, float] | None = None,
            label_at: float = 0.0) -> None:
        colour, dashed = {
            "request": (INK, 0), "control": ("#5A6B86", 1),
            "deploy": ("#E8770E", 0)
        }[kind]
        ports = ""
        if exit:
            ports += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
        if entry:
            ports += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
        style = (f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;"
                 f"endFill=1;endSize=7;strokeWidth=2;strokeColor={colour};"
                 f"dashed={dashed};fontSize=13;fontColor={INK};"
                 f"labelBackgroundColor=#ffffff;jumpStyle=arc;jumpSize=10;{ports}{FONT}")
        cid = self._id()
        array = ""
        if points:
            array = ('<Array as="points">'
                     + "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in points)
                     + "</Array>")
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(value)}" style="{style}" edge="1" '
            f'parent="1" source="{source}" target="{target}">'
            f'<mxGeometry x="{label_at}" relative="1" as="geometry">{array}'
            "</mxGeometry></mxCell>"
        )

    def legend(self, x: float, y: float, dashed_label: str = "монтиране и изходящи") -> None:
        self.text("<b>Легенда</b>", x, y, 300, 26, 14)
        for i, (label, colour, dashed) in enumerate((
            ("заявки", INK, 0), (dashed_label, "#5A6B86", 1),
            ("разгръщане", "#E8770E", 0)
        )):
            yy = y + 34 + i * 26
            self._vertex("", f"endArrow=none;html=1;strokeWidth=2;strokeColor={colour};"
                         f"dashed={dashed};shape=line;", x, yy + 6, 40, 2)
            self.text(label, x + 50, yy - 6, 260, 26, 13)

    def save(self, path: str) -> None:
        xml = (f'<mxfile><diagram name="{self.name}"><mxGraphModel grid="0" '
               'page="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               + "".join(self.cells) + "</root></mxGraphModel></diagram></mxfile>")
        with open(path, "w", encoding="utf-8") as file:
            file.write(xml)

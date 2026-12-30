// a QR code of a short link, drawn here: nothing is asked of the internet for it. Bytes, correction level L, versions 1 to 5 (one block)
import QtQuick 2.0

Rectangle {
    id: q
    property string text: ""                      // plain ASCII, up to 106 characters
    property var code: make(text)                 // { size, runs: [{ x, y, w }] }: the dark modules, side by side ones as one
    property int unit: Math.floor(width / (code.size + 8))      // whole pixels, with the four light modules around it that readers need
    height: width; radius: 12; color: "#ffffff"
    Item {
        anchors.centerIn: parent; width: q.code.size * q.unit; height: width
        Repeater {
            model: q.code.runs
            Rectangle { x: modelData.x * q.unit; y: modelData.y * q.unit; width: modelData.w * q.unit; height: q.unit; color: "#000000" }
        }
    }

    function times(a, b) { var r = 0; for (; b; b >>= 1) { if (b & 1) r ^= a; a <<= 1; if (a & 256) a ^= 285 } return r }
    function make(t) {
        var room = [19, 34, 55, 80, 108], more = [7, 10, 15, 20, 26], v = 0, n = t.length, i, j, x, y
        while (v < 4 && room[v] < n + 2) v++
        if (!n || room[v] < n + 2) return { size: 21, runs: [] }
        // the data: "bytes", how many, the bytes, and filling
        var d = [64 | n >> 4], last = (n & 15) << 4
        for (i = 0; i < n; i++) { x = t.charCodeAt(i) & 255; d.push(last | x >> 4); last = (x & 15) << 4 }
        d.push(last)
        for (i = 0; d.length < room[v]; i++) d.push(i % 2 ? 17 : 236)
        // Reed-Solomon: the rest of a division by (x - 1)(x - 2)(x - 4)...
        var g = [1], root = 1, rest = d.slice(0)
        for (i = 0; i < more[v]; i++) {
            g.push(0)
            for (j = g.length - 1; j > 0; j--) g[j] ^= times(g[j - 1], root)
            root = times(root, 2)
        }
        for (i = 0; i < more[v]; i++) rest.push(0)
        for (i = 0; i < d.length; i++) { x = rest[i]; if (x) for (j = 0; j < g.length; j++) rest[i + j] ^= times(g[j], x) }
        d = d.concat(rest.slice(d.length))
        // the fixed parts; undefined is still free
        var size = 21 + 4 * v, m = []
        for (y = 0; y < size; y++) m.push(new Array(size))
        function square(cx, cy, r) {              // rings around a middle: a finder with its light border, or the small one
            for (var b = -r; b <= r; b++) for (var a = -r; a <= r; a++) {
                var far = Math.max(Math.abs(a), Math.abs(b))
                if (cx + a >= 0 && cy + b >= 0 && cx + a < size && cy + b < size) m[cy + b][cx + a] = r === 4 ? (far !== 2 && far !== 4 ? 1 : 0) : far !== 1 ? 1 : 0
            }
        }
        for (i = 0; i < size; i++) m[6][i] = m[i][6] = 1 - i % 2
        square(3, 3, 4); square(size - 4, 3, 4); square(3, size - 4, 4)
        if (v) square(size - 7, size - 7, 2)
        // level L with mask 2 (every third column), twice
        var format = 32170, bits = 0
        for (i = 0; i < 15; i++) {
            bits = format >> i & 1
            if (i < 6) m[i][8] = bits; else if (i < 8) m[i + 1][8] = bits; else m[size - 15 + i][8] = bits
            if (i < 8) m[8][size - 1 - i] = bits; else if (i < 9) m[8][7] = bits; else m[8][14 - i] = bits
        }
        m[size - 8][8] = 1
        // the data, in pairs of columns from the right, up and down
        var at = 0, up = true
        for (x = size - 1; x > 0; x -= 2) {
            if (x === 6) x--
            for (i = 0; i < size; i++) {
                y = up ? size - 1 - i : i
                for (j = x; j > x - 2; j--) if (m[y][j] === undefined) {
                    bits = at < d.length * 8 ? d[at >> 3] >> 7 - at % 8 & 1 : 0
                    m[y][j] = j % 3 ? bits : 1 - bits
                    at++
                }
            }
            up = !up
        }
        var runs = []
        for (y = 0; y < size; y++) for (x = 0; x < size; x++) if (m[y][x]) { for (i = x; i < size && m[y][i]; i++) ; runs.push({ x: x, y: y, w: i - x }); x = i }
        return { size: size, runs: runs }
    }
}

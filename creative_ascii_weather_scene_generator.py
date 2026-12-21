"""Creative ASCII Weather Scene Generator."""
import argparse, random
from dataclasses import dataclass

def print_header(title):
    """Print a clear section header."""
    line = "=" * max(40, len(title) + 4)
    print(line); print(f"  {title}"); print(line)

def format_table(headers, rows):
    """Return an aligned plain-text table."""
    widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    def fmt(row):
        return " | ".join(str(c).ljust(widths[i]) for i, c in enumerate(row))
    sep = "-+-".join("-" * w for w in widths)
    return "\n".join([fmt(headers), sep] + [fmt(r) for r in rows])

def bar(value, maximum, width=24):
    """Return a text progress bar."""
    if maximum <= 0:
        return "[" + "-" * width + "]"
    filled = int(round(width * min(value, maximum) / maximum))
    return "[" + "#" * filled + "-" * (width - filled) + "]"

def clamp(value, low, high):
    return max(low, min(high, value))

def mean(values):
    return sum(values)/len(values) if values else 0.0

def median(values):
    if not values: return 0.0
    s=sorted(values); n=len(s)
    return s[n//2] if n%2 else (s[n//2-1]+s[n//2])/2

def percentage(part, whole):
    return round(100*part/whole,1) if whole else 0.0

def chunked(items, size):
    """Yield successive chunks of a sequence."""
    for i in range(0, len(items), size):
        yield items[i:i+size]

def dedupe(items):
    """Remove duplicates while preserving order."""
    seen=set(); out=[]
    for item in items:
        if item not in seen:
            seen.add(item); out.append(item)
    return out

def word_wrap(text, width=72):
    """Wrap text to a maximum width without breaking words."""
    lines=[]; current=""
    for word in text.split():
        if len(current)+len(word)+1>width and current:
            lines.append(current); current=word
        else:
            current=(current+" "+word).strip()
    if current: lines.append(current)
    return lines

def pluralise(count, singular, plural=None):
    return singular if count==1 else (plural or singular+"s")

def safe_divide(a, b, default=0.0):
    return a/b if b else default

def summarise_numbers(values):
    """Return count/min/max/mean/median for a numeric list."""
    if not values: return {"count":0}
    return {"count":len(values),"min":min(values),"max":max(values),
            "mean":round(mean(values),2),"median":median(values)}

@dataclass
class Scene:
    name:str; temp_c:int; advice:str; art:list
    def render(self):
        head=f"{self.name}  {self.temp_c}°C  -  {self.advice}"
        return head+"\n"+"\n".join(self.art)

def particles(width,height,count,chars,seed):
    rng=random.Random(seed); grid=[[" "]*width for _ in range(height)]
    for _ in range(count):
        grid[rng.randrange(height)][rng.randrange(width)]=rng.choice(chars)
    return ["".join(r).rstrip() for r in grid]

def sunny():
    return Scene("Sunny",32,"Hydrate and wear sunscreen",[
    r"    \   |   /",r"     .-'---'-.",r"  -- (  SUN   ) --",r"     '-.___.-'",r"    /   |   \\",
    "","        /\\        /\\","       /  \\______/  \\","______/______________\\______"])

def rainy(seed=3):
    art=["     .-~~~~-.", "   .(  cloud  ).", "  (_____________)", ""]
    art+=particles(34,6,55,["/","'","|"],seed)
    art+=["  ~  ~  puddle  ~  ~","______________________"]
    return Scene("Rainy",24,"Carry an umbrella",art)

def snowy(seed=5):
    art=["     .-~~~~-.", "   .(  cloud  ).", "  (_____________)", ""]
    art+=particles(34,6,40,["*",".","+"],seed)
    art+=["   /\\   snowman  o","  /  \\___       /|\\","______________________"]
    return Scene("Snowy",2,"Wear warm layers",art)

def storm(seed=9):
    art=["   .-~~~~~~~~-.", " .(  dark cloud ).", "(________________)", ""]
    art+=particles(34,3,30,["/","|"],seed)
    art+=[r"        /\/",r"       / /",r"      /_/",r"     / /","    /_/","______________________"]
    return Scene("Thunderstorm",26,"Stay indoors, avoid trees",art)

def rainbow():
    return Scene("Rainbow",27,"Perfect photo weather",[
    "        .-~~~~~~~~-.", "     .-'  R O Y G B  '-.", "   .'   .-~~~~~~~~-.   '.",
    "  /   .'            '.   \\", " |   /                \\   |",
    "_____/__________________\\_____","   flowers  *  *  *  *"])

BUILDERS={"sunny":sunny,"rainy":rainy,"snowy":snowy,"storm":storm,"rainbow":rainbow}

# --- Reporting helpers ---------------------------------------------------
def to_markdown_table(headers, rows):
    """Render rows as a GitHub-flavoured Markdown table."""
    head = "| " + " | ".join(str(h) for h in headers) + " |"
    sep = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join([head, sep] + body)

def bullet_list(items, marker="-"):
    """Return items as a simple bullet list."""
    return "\n".join(f"{marker} {item}" for item in items)

def numbered_list(items):
    """Return items as a numbered list."""
    return "\n".join(f"{i}. {item}" for i, item in enumerate(items, 1))

def truncate(text, width=60, suffix="..."):
    """Shorten text to width characters, adding a suffix if cut."""
    text = str(text)
    if len(text) <= width:
        return text
    return text[: max(0, width - len(suffix))].rstrip() + suffix

def rating_label(score, maximum=100):
    """Convert a numeric score into a short quality label."""
    pct = percentage(score, maximum)
    if pct >= 90:
        return "excellent"
    if pct >= 75:
        return "good"
    if pct >= 55:
        return "fair"
    return "needs work"

def demo():
    print_header("Creative ASCII Weather Scene Generator")
    for name,fn in BUILDERS.items():
        print("\n"+fn().render())
    print("\nRain variation (different seed):\n"+rainy(seed=99).render())
    rows=[[n,fn().temp_c,fn().advice] for n,fn in BUILDERS.items()]
    print("\n"+format_table(["Scene","Temp C","Advice"],rows))
def main():
    p=argparse.ArgumentParser(); p.add_argument("--scene",choices=list(BUILDERS)); a=p.parse_args()
    print(BUILDERS[a.scene]().render()) if a.scene else demo()
if __name__=="__main__": main()

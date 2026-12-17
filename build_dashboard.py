from pathlib import Path
root=Path(__file__).resolve().parent
template=(root/'src/dashboard_template.html').read_text()
data=(root/'results/experiment.json').read_text()
(root/'Morpheus_Landing_Lab.html').write_text(template.replace('__DATA__',data))

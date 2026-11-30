from string import Template

from paths import PROMPTS_DIR


def load_prompt(name: str, **values: str) -> str:
    # reads prompts/{name}.md and fills every $key / ${key} in one pass
    text = (PROMPTS_DIR / f"{name}.md").read_text(encoding="utf-8")
    template = Template(text)

    for key in template.get_identifiers():
        if key not in values:
            raise ValueError(f"missing {key}")

    return template.substitute(values)

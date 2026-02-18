"""Generate metadata.json and category_index.json for templates."""

import json
from pathlib import Path


def generate_template_metadata():
    """Generate metadata and category index for all templates."""
    templates_dir = Path("data/templates")
    metadata = {}
    category_index = {
        "by_industry": {},
        "by_use_case": {},
        "by_complexity": {},
        "by_tags": {},
    }

    # Find all template JSON files
    template_files = list(templates_dir.rglob("*.json"))
    template_files = [
        f
        for f in template_files
        if f.name not in ["metadata.json", "category_index.json"]
    ]

    for template_file in template_files:
        try:
            with open(template_file, encoding="utf-8") as f:
                template = json.load(f)

            template_id = template["id"]
            category = template["category"]

            # Add to metadata
            metadata[template_id] = {
                "id": template_id,
                "name": template["name"],
                "description": template["description"],
                "category": category,
                "version": template["version"],
                "created_by": template["created_by"],
                "created_at": template["created_at"],
                "updated_at": template.get("updated_at"),
                "is_custom": template["is_custom"],
                "base_template_id": template.get("base_template_id"),
                "usage_metrics": template["usage_metrics"],
                "file_path": str(template_file).replace("\\", "/"),
                "template_type": "ODCSTemplate",
            }

            # Template info for index
            template_info = {
                "id": template_id,
                "name": template["name"],
                "popularity_score": 0.0,
            }

            # Index by industry
            industry = category.get("industry", "custom")
            if industry not in category_index["by_industry"]:
                category_index["by_industry"][industry] = []
            category_index["by_industry"][industry].append(template_info)

            # Index by use_case
            use_case = category["use_case"]
            if use_case not in category_index["by_use_case"]:
                category_index["by_use_case"][use_case] = []
            category_index["by_use_case"][use_case].append(template_info)

            # Index by complexity
            complexity = category["complexity_level"]
            if complexity not in category_index["by_complexity"]:
                category_index["by_complexity"][complexity] = []
            category_index["by_complexity"][complexity].append(template_info)

            # Index by tags
            for tag in category.get("tags", []):
                if tag not in category_index["by_tags"]:
                    category_index["by_tags"][tag] = []
                category_index["by_tags"][tag].append(template_info)

        except Exception as e:
            print(f"Error processing {template_file}: {e}")

    # Save metadata
    with open("data/templates/metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    # Save category index
    with open("data/templates/category_index.json", "w", encoding="utf-8") as f:
        json.dump(category_index, f, indent=2)

    print(f"Generated metadata for {len(metadata)} templates")
    print(f"Industries: {list(category_index['by_industry'].keys())}")
    print(f"Use cases: {list(category_index['by_use_case'].keys())}")
    print(f"Complexity levels: {list(category_index['by_complexity'].keys())}")


if __name__ == "__main__":
    generate_template_metadata()

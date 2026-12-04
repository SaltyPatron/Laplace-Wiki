# COCO

COCO is a multi-modal image, object-detection, segmentation, and captioning corpus pairing lossless 2D image decompositions with grounded object instances, category hierarchies, and natural-language caption trajectories.

## Source

COCO ([Common Objects in Context](https://cocodataset.org/)) is admitted through a lossless compositional image codec (pixels as universal compositional numbers, never private pixel alphabets or JPEG DCT blobs) paired with a declarative JSON `.recipe` under one `COCO` witness trunk (`class AcademicCurated`). Every image file decomposes into its canonical 2D spatial/pixel hierarchy while the companion annotation JSON files bind captions, categories, bounding boxes, and segmentation polygons/RLE masks onto that exact image content entity.

Under the Recording Law ([Corpora](README.md#page-shape)):

- **Internal pointers resolved via `key`/`refer`:** `image.id`, `category.id`, and annotation `id` are COCO-internal integer pointers: `image_id` resolves directly to the decomposed image trunk (matched via `file_name`), `category_id` resolves to the category's canonical `name`, and raw numeric IDs are recorded nowhere.
- **Cross-modal collision:** Every natural-language `caption` decomposes by UAX #29 to sentences, words, graphemes, and Tier-0 codepoints, colliding directly with lexical, WordNet, Wiktionary, and Wikipedia entities on the same `lp_id`s, while `category` → `supercategory` attests taxonomic hierarchy (`[dog, supercategory, animal]`).

## Publisher record format

| Record | Fields | Laplace semantics | Specification |
| --- | --- | --- | --- |
| `images[]` | `id`, `width`, `height`, `file_name`, `license`, `flickr_url`, `coco_url`, `date_captured` | `id` (`key`) binds `file_name`'s decomposed image entity (`[width, height]` intrinsic dimensions; `date_captured` retained as capture provenance) | [COCO Data Format](https://github.com/cocodataset/cocodataset.github.io/blob/master/dataset/format-data.htm) |
| `categories[]` | `id`, `name`, `supercategory` | `id` (`key`) resolves to category `name`, attesting `[name, supercategory]` taxonomic link | [COCO Object Detection](https://github.com/cocodataset/cocodataset.github.io/blob/master/dataset/format-data.htm) |
| `annotations[]` (instances) | `id`, `image_id`, `category_id`, `segmentation`, `area`, `bbox`, `iscrowd` | `id` omitted (`key`); `image_id` → image entity (`refer`); `category_id` → category `name` (`refer`); attests grounded region `[image, bbox / segmentation]` labeled with `category` (`iscrowd` qualifier, `area` observation) | [COCO Object Detection](https://github.com/cocodataset/cocodataset.github.io/blob/master/dataset/format-data.htm) |
| `annotations[]` (captions) | `id`, `image_id`, `caption` | `id` omitted (`key`); `image_id` → image entity (`refer`); attests `[image, caption_sentence]` linking visual structure to UAX #29 text | [COCO Image Captioning](https://github.com/cocodataset/cocodataset.github.io/blob/master/dataset/format-data.htm) |

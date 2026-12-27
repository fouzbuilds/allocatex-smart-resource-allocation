"""API routers + shared list helper (search / sort / pagination)."""

from ..datastructures import merge_sort, quick_sort


def paginate(items, search, sort, page, page_size, search_fields, sort_fields):
    if search:
        q = search.lower()
        items = [i for i in items
                 if any(q in str(i.get(f, "")).lower() for f in search_fields)]
    if sort in sort_fields:
        # merge sort for text keys (stable), quick sort otherwise
        sorter = merge_sort if sort in ("name", "roll", "section") else quick_sort
        items = sorter(items, key=lambda i: str(i.get(sort, "")).lower()
                       if isinstance(i.get(sort), str) else i.get(sort, 0))
    total = len(items)
    start = max(page - 1, 0) * page_size
    return {"items": items[start:start + page_size], "total": total}

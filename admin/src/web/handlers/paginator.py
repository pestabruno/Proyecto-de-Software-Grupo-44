def get_config_pager(page, total_pages):

    max_visible_pages = 8
    start_page = max(1, page - 3)
    end_page = min(total_pages, page + 4)

    if total_pages <= max_visible_pages:
        start_page = 1
        end_page = total_pages
    else:
        if page <= 4:
            start_page = 1
            end_page = max_visible_pages
        elif page + 4 > total_pages:
            start_page = total_pages - (max_visible_pages - 1)
            end_page = total_pages

    return max_visible_pages, start_page, end_page

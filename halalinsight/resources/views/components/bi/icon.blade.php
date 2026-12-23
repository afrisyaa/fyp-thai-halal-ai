@props(['name'])
{{-- Line icons for the bilingual pages. Usage: <x-bi.icon name="ok" /> --}}
@php($icons = [
    'grid' => '<rect x="4" y="4" width="6" height="8" rx="1"/><rect x="14" y="4" width="6" height="4" rx="1"/><rect x="14" y="12" width="6" height="8" rx="1"/><rect x="4" y="16" width="6" height="4" rx="1"/>',
    'up' => '<path d="M12 15V4M8 8l4-4 4 4M4 14v5h16v-5"/>',
    'hist' => '<path d="M4 12a8 8 0 1 0 2.500-5.800L4 8.500M4 4v4.500h4.500M12 8v4l3 2"/>',
    'user' => '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="10" r="3"/><path d="M6.500 18.500c1.500-3.500 9.500-3.500 11 0"/>',
    'out' => '<path d="M10 4H5v16h5M15 8l4 4-4 4M19 12H9"/>',
    'box' => '<path d="M12 3l8 4.500v9L12 21l-8-4.500v-9zM4 7.500l8 4.500 8-4.500M12 12v9"/>',
    'ok' => '<circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/>',
    'x' => '<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6M15 9l-6 6"/>',
    'clock' => '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'warn' => '<circle cx="12" cy="12" r="9"/><path d="M12 7.500v5M12 16v.1"/>',
    'list' => '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 3h6v3H9zM9 11h6M9 15h6"/>',
    'docs' => '<path d="M6 3h8l4 4v14H6zM14 3v4h4M9 14l2 2 4-4"/>',
    'back' => '<path d="M20 12H4M10 6l-6 6 6 6"/>',
    'go' => '<path d="M4 12h16M14 6l6 6-6 6"/>',
    'trend' => '<path d="M3 17l6-6 4 4 8-8M15 7h6v6"/>',
    'tag' => '<path d="M4 4h8l8 8-8 8-8-8z"/><path d="M8.500 8.500v.1"/>',
    'target' => '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    'brief' => '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V4h6v3M3 13h18"/>',
    'img' => '<rect x="4" y="4" width="16" height="16" rx="2"/><circle cx="9" cy="9" r="1.500"/><path d="M5 18l5-5 3 3 2-2 4 4"/>',
    'spark' => '<path d="M12 4l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
    'people' => '<circle cx="9" cy="8" r="3.500"/><path d="M3 20c0-7 12-7 12 0M16 5a3 3 0 0 1 0 6M18 14c2 1 3 3 3 6"/>',
    'dl' => '<path d="M12 4v11M8 11l4 4 4-4M4 17v3h16v-3"/>',
    'shield' => '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.500-1-8-4-8-9V6z"/><path d="M8.500 12l2.500 2.500 4.500-5"/>',
    'star' => '<path d="M12 4l2.400 5 5.600.700-4.100 3.800 1.100 5.500-5-2.800-5 2.800 1.100-5.500L4 9.700 9.600 9z"/>',
])
<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">{!! $icons[$name] !!}</svg>

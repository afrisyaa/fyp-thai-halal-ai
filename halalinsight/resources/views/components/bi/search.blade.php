@props(['label'])
{{-- Search box of the admin tables, press Enter to search --}}
<form class="search" method="GET" role="search">
    <x-bi.icon name="find" />
    <input class="input" type="search" name="q" value="{{ request('q') }}" placeholder="{{ $label }}" aria-label="{{ $label }}">
</form>

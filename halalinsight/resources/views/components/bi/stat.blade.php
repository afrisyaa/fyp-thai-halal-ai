@props(['icon', 'colour' => '', 'number', 'label'])
<div class="card stat">
    <span class="tile {{ $colour }}"><x-bi.icon :name="$icon" /></span>
    <b>{{ $number }}</b>
    <span class="muted">{{ $label }}</span>
</div>

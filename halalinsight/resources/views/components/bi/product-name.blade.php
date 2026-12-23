@props(['product', 'both' => false])
{{-- Halal officer pages. A Thai product name is shown in English (lists), or in English and Thai (both, on the review page).
     The English name comes from the cache; if it is not there yet, partials/productNames asks for it. --}}
@php
    $name = $product->product_name;
    $thai = preg_match('/\p{Thai}/u', $name);
    $english = $thai ? app(\App\Services\ThaiTranslator::class)->cachedEnglishName($name) : null;
    $translate = $thai && ($both || app()->getLocale() === 'en');
@endphp
@if ($translate && $english)
    <span title="{{ $name }}">{{ $english }}@if ($both)<small lang="th">{{ $name }}</small>@endif</span>
@else
    <span @if ($translate) class="product-name" data-product="{{ $product->product_id }}" data-both="{{ $both ? 1 : 0 }}" @endif>{{ $name }}</span>
@endif

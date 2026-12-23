@extends('bilingual.layout.layoutApp')
{{-- Shared top part of the four result pages of the distributor --}}

@section('back')
    <a class="back" href="{{ route('bi.distributor.analysis-history') }}"><x-bi.icon name="back" />{{ __('Back to Analysis History') }}</a>
@endsection
@section('title', __('Verification Result'))
@section('subtitle', __('AI analysis results for :name', ['name' => $product->product_name]))

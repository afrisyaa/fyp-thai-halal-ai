@extends('layout.layoutAdmin')

@section('title', 'Market Items')
@section('subtitle', 'The products used for the category and market score')
@section('action')
    <x-bi.search label="Search product, brand or category" />
@endsection

@section('content')
    <x-bi.dataset title="Market Items" :rows="$items" :action="route('admin.dataset-items.import')" columns="ID, Product Title, Brand Name, Ingredients, Rating Score, Total Reviews, Seller ID, Category Path, Current Price, Currency, Location">
        <tr><th>Product</th><th>Category</th><th>Rating</th><th>Reviews</th><th>Price</th></tr>
        @foreach ($items as $row)
            <tr>
                <td style="padding: 1rem; width: 1%;">{{ $row->id }}</td>
                <td>{{ $row->product_title }}<small>{{ $row->brand_name }} &middot; {{ $row->location }}</small>
                    <details class="small"><summary>Ingredients</summary>{{ $row->ingredients }}</details></td>
                <td>{{ $row->category_path }}</td>
                <td>{{ $row->rating_score }}</td>
                <td>{{ $row->total_reviews }}</td>
                <td class="nowrap">{{ $row->currency }} {{ $row->current_price }}</td>
            </tr>
        @endforeach
    </x-bi.dataset>
@endsection

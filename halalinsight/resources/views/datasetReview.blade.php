@extends('layout.layoutAdmin')

@section('title', 'Customer Reviews')
@section('subtitle', 'The reviews used for the sentiment score')
@section('action')
    <x-bi.search label="Search review or category" />
@endsection

@section('content')
    <x-bi.dataset title="Customer Reviews" :rows="$reviews" :action="route('admin.dataset-reviews.import')" columns="ID, Rating, Review Content, Like Count, Category">
        <tr><th>ID</th><th>Review</th><th>Rating</th><th>Likes</th><th>Category</th></tr>
        @foreach ($reviews as $row)
            <tr>
                <td style="padding: 1rem;">{{ $row->id }}</td>
                <td>{{ $row->review_content }}</td>
                <td>{{ $row->rating }}</td>
                <td>{{ $row->like_count }}</td>
                <td class="nowrap">{{ $row->category }}</td>
            </tr>
        @endforeach
    </x-bi.dataset>
@endsection

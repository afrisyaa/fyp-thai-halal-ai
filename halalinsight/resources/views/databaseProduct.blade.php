@extends('layout.layoutAdmin')

@section('title', 'Products')
@section('subtitle', 'Manage the products uploaded by distributors')
@section('action')
    <x-bi.search label="Search product or category" />
@endsection

@section('content')
    <section class="card">
        <div class="card-head">
            <h2>All products</h2>
            <span class="badge grey">{{ $productTable->total() }} products</span>
        </div>
        @if ($productTable->isEmpty())
            <p class="empty">No products found.</p>
        @else
            <div class="table-wrap"><table>
                <tr><th>Product</th><th>Category</th><th>Label</th><th>Submitted</th><th>Status</th><th></th></tr>
                @foreach ($productTable as $product)
                    <tr>
                        <td>{{ $product->product_name }}<small>ID {{ $product->product_id }} &middot; {{ $product->user?->first_name }} {{ $product->user?->last_name }}</small></td>
                        <td>{{ $product->category ?? '-' }}</td>
                        <td class="nowrap"><a href="{{ route('admin.database-product.image', ['product' => $product, 'v' => sha1($product->ingredient_image)]) }}" target="_blank" rel="noopener" aria-label="{{ $product->product_name }} ingredient image">View label</a></td>
                        <td class="nowrap">{{ $product->created_at->timezone('Asia/Kuala_Lumpur')->format('d/m/Y') }}</td>
                        <td><x-bi.badge :status="$product->status" /></td>
                        <td class="end"><a class="button line table" href="{{ route('admin.database-product.edit', $product) }}"><x-bi.icon name="edit" />Edit</a></td>
                    </tr>
                @endforeach
            </table></div>
            <x-bi.pager :rows="$productTable" />
        @endif
    </section>
@endsection

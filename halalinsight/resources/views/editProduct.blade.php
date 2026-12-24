@extends('layout.layoutAdmin')

@section('title', 'Edit Product')
@section('subtitle', 'Update '.$product->product_name)
@section('back')
    <a class="back" href="{{ route('admin.database-product') }}"><x-bi.icon name="back" />Back to Products</a>
@endsection

@section('content')
    @php($image = route('admin.database-product.image', ['product' => $product, 'v' => sha1($product->ingredient_image)]))
    <div class="result">
        <div class="stack">
            <form class="card" id="edit-form" method="POST" action="{{ route('admin.database-product.edit.update', $product) }}">
                @csrf
                @method('PATCH')
                <div class="card-head"><h2>Product Information</h2></div>
                <div class="card-body">
                    <div class="field">
                        <label for="product_name">Product Name</label>
                        <input class="input" id="product_name" name="product_name" type="text" value="{{ old('product_name', $product->product_name) }}" maxlength="255" required>
                    </div>
                    <div class="field">
                        <label for="note">Reviewer Note</label>
                        <textarea class="input" id="note" name="note" maxlength="255" rows="4">{{ old('note', $product->note) }}</textarea>
                    </div>
                </div>
            </form>

            <div class="actions" style="justify-content: space-between;">
                <form method="POST" action="{{ route('admin.database-product.edit.delete', $product) }}" onsubmit="return confirm('Delete this product?')">
                    @csrf
                    @method('DELETE')
                    <button class="button red" type="submit"><x-bi.icon name="x" />Delete Product</button>
                </form>
                <button class="button" type="submit" form="edit-form"><x-bi.icon name="ok" />Save Changes</button>
            </div>
        </div>

        <div class="stack">
            <section class="card">
                <div class="card-head"><h2>Review Information</h2><x-bi.badge :status="$product->status" /></div>
                <dl class="card-body pairs">
                    <div><dt>Distributor</dt><dd>{{ $product->user?->first_name }} {{ $product->user?->last_name }} (ID {{ $product->user_id }})</dd></div>
                    <div><dt>Category</dt><dd>{{ $product->category ?? '-' }}</dd></div>
                    <div><dt>Reviewer ID</dt><dd>{{ $product->reviewer_id ?? 'Not reviewed' }}</dd></div>
                    <div><dt>Submitted</dt><dd>{{ $product->created_at->timezone('Asia/Kuala_Lumpur')->format('d/m/Y H:i') }}</dd></div>
                    <div><dt>Last updated</dt><dd>{{ $product->updated_at->timezone('Asia/Kuala_Lumpur')->format('d/m/Y H:i') }}</dd></div>
                </dl>
            </section>
            <section class="card">
                <div class="card-head"><h2>Current ingredient image:</h2></div>
                <a class="label-photo" href="{{ $image }}" target="_blank" rel="noopener"><img src="{{ $image }}" alt="{{ $product->product_name }} ingredient image"></a>
            </section>
        </div>
    </div>
@endsection

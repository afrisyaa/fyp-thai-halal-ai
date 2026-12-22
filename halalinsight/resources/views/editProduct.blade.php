@extends('layout.layoutAdmin')

<title>Edit Product</title>

@section('content')
    <section>
        <a href="{{ route('admin.database-product') }}" class="nav-back">🡰 Back to Product Table</a><br>
        <p style="margin-top: 2%; margin-bottom: 0; font-size: 30px; font-weight: bold;">Edit Product</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">Update {{ $product->product_name }}</p>

        <div class="card-container">
            <div class="card2">
                @if ($errors->any())
                    <div role="alert" style="color: #b42318;">
                        <p>Please correct the following errors:</p>
                        <ul>
                            @foreach ($errors->all() as $error)
                                <li>{{ $error }}</li>
                            @endforeach
                        </ul>
                    </div>
                @endif

                <form method="POST" action="{{ route('admin.database-product.edit.update', $product) }}" enctype="multipart/form-data">
                    @csrf
                    @method('PATCH')

                    <h2>Product Information</h2>
                    <label for="product_name">Product Name</label>
                    <input id="product_name" name="product_name" type="text" value="{{ old('product_name', $product->product_name) }}" maxlength="255" required>

                    <label for="note">Review Note</label>
                    <textarea id="note" name="note" maxlength="255" rows="4">{{ old('note', $product->note) }}</textarea>

                    <p>Ingredient image: 
                        <a href="{{ route('admin.database-product.image', ['product' => $product, 'v' => sha1($product->ingredient_image)]) }}" target="_blank" rel="noopener">{{ $product->product_name }} ingredient image</a>
                    </p>

                    <h2>Review Information</h2>
                    <dl class="product-details">
                        <dt>Distributor:</dt>
                        <dd>{{ $product->user?->first_name }} {{ $product->user?->last_name }} (ID: {{ $product->user_id }})</dd>

                        <dt>Category:</dt>
                        <dd>{{ $product->category }}</dd>

                        <dt>Status:</dt>
                        <dd>{{ $product->status }}</dd>

                        <dt>Reviewer ID:</dt>
                        <dd>{{ $product->reviewer_id ?? 'Not reviewed' }}</dd>

                        <dt>Submitted:</dt>
                        <dd>{{ $product->created_at }}</dd>

                        <dt>Last updated:</dt>
                        <dd>{{ $product->updated_at }}</dd>
                    </dl>
                    <br>
                    <button class="profile-save-button" type="submit">Save Changes</button>
                </form>

                <form method="POST" action="{{ route('admin.database-product.edit.delete', $product) }}" onsubmit="return confirm('Delete this product?')">
                    @csrf
                    @method('DELETE')
                    <button class="delete-button" type="submit">Delete Product</button>
                </form>
            </div>
        </div>
    </section>
@endsection

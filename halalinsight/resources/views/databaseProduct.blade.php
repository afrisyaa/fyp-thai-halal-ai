@extends('layout.layoutAdmin')

<title>Product Database</title>

@section('style')
    <style>
        .nav.active {
            background-color: rgb(22, 163, 74);
            color: #fff;
        }
    </style>
@endsection

@section('content')
    <section>
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">Product Table</p>
        <p style="font-size: 17px; font-weight: normal; color: #666; margin-top: 1%;">Manage uploaded products</p>
        @if (session('status'))
            <p role="status" style="color: #16994a;">{{ session('status') }}</p>
        @endif

        <div class="card-container">
            <div class="card" style="margin-top: 1%; overflow-x: auto; max-height: 800px;">
                <table>
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Category</th>
                        <th>Ingredients</th>
                        <th>Dist. ID</th>
                        <th>Rev. ID</th>
                        <th>Date Submitted</th>
                        <th>Last Updated</th>
                        <th>Status</th>
                        <th>Note</th>
                        <th>Action</th>
                    </tr>
                    @foreach($productTable as $product)
                    <tr>
                        <td>{{ $product->product_id }}</td>
                        <td>{{ $product->product_name }}</td>
                        <td>{{ $product->category }}</td>
                        <td>
                            <a href="{{ route('admin.database-product.image', ['product' => $product, 'v' => sha1($product->ingredient_image)]) }}" target="_blank" rel="noopener">{{ $product->product_name }} ingredient image</a>
                        </td>
                        <td>{{ $product->user_id }}</td>
                        <td>{{ $product->reviewer_id }}</td>
                        <td>{{ $product->created_at }}</td>
                        <td>{{ $product->updated_at }}</td>
                        <td>{{ $product->status }}</td>
                        <td>{{ $product->note }}</td>
                        <td><a class="edit-button" href="{{ route('admin.database-product.edit', $product) }}">Edit</a></td>
                    </tr>
                    @endforeach
                </table>
            </div>
        </div>
    </section>
@endsection
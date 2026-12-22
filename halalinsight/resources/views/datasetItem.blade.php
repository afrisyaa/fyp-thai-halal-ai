@extends('layout.layoutAdmin')

<title>Item Dataset</title>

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
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">Item Dataset</p>
        <p style="font-size: 17px; font-weight: normal; color: #666; margin-top: 1%;">Manage item entries</p>
        @if (session('status'))
            <p role="status" style="color: #16994a;">{{ session('status') }}</p>
        @endif
        @if ($errors->any())
            <div role="alert" style="color: #b91c1c;">
                @foreach ($errors->all() as $error)
                    <p>{{ $error }}</p>
                @endforeach
            </div>
        @endif

        <div class="card-container" style="margin-bottom: 0;">
            <div class="card" style="margin-top: 1%; overflow-x: auto; max-height: 600px;">
                <table>
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Brand</th>
                        <th>Ingredients</th>
                        <th>Rating</th>
                        <th>Review Count</th>
                        <th>Seller ID</th>
                        <th>Category</th>
                        <th>Price</th>
                        <th>Currency</th>
                        <th>Location</th>
                    </tr>
                    @foreach($items as $item)
                    <tr>
                        <td>{{ $item->id }}</td>
                        <td>{{ $item->product_title }}</td>
                        <td>{{ $item->brand_name }}</td>
                        <td>{{ $item->ingredients }}</td>
                        <td>{{ $item->rating_score }}</td>
                        <td>{{ $item->total_reviews }}</td>
                        <td>{{ $item->seller_id }}</td>
                        <td>{{ $item->category_path }}</td>
                        <td>{{ $item->current_price }}</td>
                        <td>{{ $item->currency }}</td>
                        <td>{{ $item->location }}</td>
                    </tr>
                    @endforeach
                </table>
            </div>
        </div>

        <div class="card-container" style="margin-top: 0;">
            <div class="card2">
                <h2>Replace item dataset</h2>
                <form method="POST" action="{{ route('admin.dataset-items.import') }}" enctype="multipart/form-data">
                    @csrf
                    <label for="dataset">CSV columns: ID, Product Title, Brand Name, Ingredients, Rating Score, Total Reviews, Seller ID, Category Path, Current Price, Currency, Location</label>
                    <br><br>
                    <input id="dataset" name="dataset" type="file" accept=".csv,text/csv" required>
                    <br><br>
                    <button class="profile-save-button" type="submit">Upload CSV</button>
                </form>
            </div>
        </div>
    </section>
@endsection
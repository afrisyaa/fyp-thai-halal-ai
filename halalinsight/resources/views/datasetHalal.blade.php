@extends('layout.layoutAdmin')

<title>Halal Dataset</title>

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
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">Halal Dataset</p>
        <p style="font-size: 17px; font-weight: normal; color: #666; margin-top: 1%;">Manage halal entries</p>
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
                        <th>Label</th>
                    </tr>
                    @foreach($halal as $halal)
                    <tr>
                        <td>{{ $halal->id }}</td>
                        <td>{{ $halal->name }}</td>
                        <td>{{ $halal->label }}</td>
                    </tr>
                    @endforeach
                </table>
            </div>
        </div>

        <div class="card-container" style="margin-top: 0;">
            <div class="card2">
                <h2>Replace halal dataset</h2>
                <form method="POST" action="{{ route('admin.dataset-halal.import') }}" enctype="multipart/form-data">
                    @csrf
                    <label for="dataset">CSV columns: id, name, label</label>
                    <br><br>
                    <input id="dataset" name="dataset" type="file" accept=".csv,text/csv" required>
                    <br><br>
                    <button class="profile-save-button" type="submit">Upload CSV</button>
                </form>
            </div>
        </div>
    </section>
@endsection
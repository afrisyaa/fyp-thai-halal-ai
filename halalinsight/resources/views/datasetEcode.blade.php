@extends('layout.layoutAdmin')

<title>E-code Dataset</title>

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
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">E-code Dataset</p>
        <p style="font-size: 17px; font-weight: normal; color: #666; margin-top: 1%;">Manage e-code entries</p>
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
                        <th>E-code</th>
                        <th>Name</th>
                        <th>Status</th>
                    </tr>
                    @foreach($ecodes as $ecode)
                    <tr>
                        <td>{{ $ecode->ecode }}</td>
                        <td>{{ $ecode->name }}</td>
                        <td>{{ $ecode->status }}</td>
                    </tr>
                    @endforeach
                </table>
            </div>
        </div>

        <div class="card-container" style="margin-top: 0;">
            <div class="card2">
                <h2>Replace e-code dataset</h2>
                <form method="POST" action="{{ route('admin.dataset-ecode.import') }}" enctype="multipart/form-data">
                    @csrf
                    <label for="dataset">CSV columns: ecode, name, status</label>
                    <br><br>
                    <input id="dataset" name="dataset" type="file" accept=".csv,text/csv" required>
                    <br><br>
                    <button class="profile-save-button" type="submit">Upload CSV</button>
                </form>
            </div>
        </div>
    </section>
@endsection
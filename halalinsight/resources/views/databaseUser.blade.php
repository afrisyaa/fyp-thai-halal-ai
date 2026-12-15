@extends('layout.layoutAdmin')

<title>User Database</title>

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
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">User Table</p>
        <p style="font-size: 17px; font-weight: normal; color: #666; margin-top: 1%;">Manage staff and distributor accounts</p>
        @if (session('status'))
            <p role="status" style="color: #16994a;">{{ session('status') }}</p>
        @endif
        
        <div class="card-container" style="margin-bottom: 0;">
            <div class="card" style="padding: 0;">
                <h2>Staff ({{ $staffCount }} Users)</h2>
            </div>
        </div>

        <div class="card-container">
            <div class="card" style="margin-top: 1%; overflow-x: auto; max-height: 400px;">
                <table>
                    <tr>
                        <th>ID</th>
                        <th>First Name</th>
                        <th>Last Name</th>
                        <th>Email</th>
                        <th>Phone Num.</th>
                        <th>Company Name</th>
                        <th>Company Address</th>
                        <th>BRN</th>
                        <th>Approved</th>
                        <th>Rejected</th>
                        <th>Action</th>
                    </tr>
                    @foreach($staffTable as $user)
                    <tr>
                        <td>{{ $user->id }}</td>
                        <td>{{ $user->first_name }}</td>
                        <td>{{ $user->last_name }}</td>
                        <td>{{ $user->email }}</td>
                        <td>{{ $user->phone_number }}</td>
                        <td>{{ $user->company_name }}</td>
                        <td>{{ $user->company_address }}</td>
                        <td>{{ $user->business_reg }}</td>
                        <td>{{ $user->approved_products }}</td>
                        <td>{{ $user->rejected_products }}</td>
                        <td><a class="edit-button" href="{{ route('admin.database-user.edit', $user) }}">Edit</a></td>
                    </tr>
                    @endforeach
                </table>
            </div>
        </div>

        <div class="card-container" style="margin-bottom: 0;">
            <div class="card" style="padding: 0;">
                <h2>Distributor ({{ $distributorCount }} Users)</h2>
            </div>
        </div>

        <div class="card-container">
            <div class="card" style="margin-top: 1%; overflow-x: auto; max-height: 400px;">
                <table>
                    <tr>
                        <th>ID</th>
                        <th>First Name</th>
                        <th>Last Name</th>
                        <th>Email</th>
                        <th>Phone Num.</th>
                        <th>Company Name</th>
                        <th>Company Address</th>
                        <th>BRN</th>
                        <th>Action</th>
                    </tr>
                    @foreach($distributorTable as $user)
                    <tr>
                        <td>{{ $user->id }}</td>
                        <td>{{ $user->first_name }}</td>
                        <td>{{ $user->last_name }}</td>
                        <td>{{ $user->email }}</td>
                        <td>{{ $user->phone_number }}</td>
                        <td>{{ $user->company_name }}</td>
                        <td>{{ $user->company_address }}</td>
                        <td>{{ $user->business_reg }}</td>
                        <td><a class="edit-button" href="{{ route('admin.database-user.edit', $user) }}">Edit</a></td>
                    </tr>
                    @endforeach
                </table>
            </div>
        </div>
    </section>
@endsection
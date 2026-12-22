<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Hash;
use Tests\TestCase;

class RegistrationTest extends TestCase
{
    use RefreshDatabase;

    public function test_registration_form_is_displayed(): void
    {
        $response = $this->get(route('register'));

        $response->assertOk();
        $response->assertSee('action="'.route('register.store').'"', false);
        $response->assertSee('name="_token"', false);
        $response->assertSee('name="first_name"', false);
        $response->assertSee('name="last_name"', false);
        $response->assertSee('value="distributor"', false);
        $response->assertSee('value="staff"', false);
        $response->assertSee('name="password_confirmation"', false);
    }

    public function test_registration_stores_user_and_company_details_with_a_hashed_password(): void
    {
        $response = $this->post(route('register.store'), [
            'first_name' => 'Amina',
            'last_name' => 'Rahman',
            'email' => 'amina@example.com',
            'phone_number' => '+60123456789',
            'position' => 'Manager',
            'password' => 'secure-password',
            'password_confirmation' => 'secure-password',
            'company_name' => 'Amina Foods',
            'company_address' => 'Kuala Lumpur',
            'business_reg' => 'BR-12345',
            'status' => 'distributor',
        ]);

        $user = User::where('email', 'amina@example.com')->firstOrFail();

        $response->assertRedirect(route('login'));
        $response->assertSessionHas('status');
        $this->assertSame('Amina Rahman', $user->name);
        $this->assertSame('Amina', $user->first_name);
        $this->assertSame('Rahman', $user->last_name);
        $this->assertSame('+60123456789', $user->phone_number);
        $this->assertSame('Manager', $user->position);
        $this->assertSame('Amina Foods', $user->company_name);
        $this->assertSame('Kuala Lumpur', $user->company_address);
        $this->assertSame('BR-12345', $user->business_reg);
        $this->assertSame('distributor', $user->status);
        $this->assertTrue(Hash::check('secure-password', $user->password));
    }

    public function test_registration_stores_selected_staff_role(): void
    {
        $this->post(route('register.store'), [
            'first_name' => 'Sam',
            'last_name' => 'Lee',
            'email' => 'sam@example.com',
            'phone_number' => '+60123456789',
            'position' => 'Reviewer',
            'password' => 'secure-password',
            'password_confirmation' => 'secure-password',
            'company_name' => 'Example Company',
            'company_address' => 'Kuala Lumpur',
            'business_reg' => 'BR-54321',
            'status' => 'staff',
        ])->assertRedirect(route('login'));

        $this->assertDatabaseHas('users', [
            'email' => 'sam@example.com',
            'name' => 'Sam Lee',
            'first_name' => 'Sam',
            'last_name' => 'Lee',
            'status' => 'staff',
        ]);
    }

    public function test_registration_rejects_duplicate_emails_and_unconfirmed_passwords(): void
    {
        User::factory()->create(['email' => 'existing@example.com']);

        $response = $this->from(route('register'))->post(route('register.store'), [
            'first_name' => 'New',
            'last_name' => 'User',
            'email' => 'existing@example.com',
            'phone_number' => '+60123456789',
            'position' => 'Manager',
            'password' => 'secure-password',
            'password_confirmation' => 'different-password',
            'company_name' => 'New Company',
            'company_address' => 'Kuala Lumpur',
            'business_reg' => 'BR-67890',
            'status' => 'distributor',
        ]);

        $response->assertRedirect(route('register'));
        $response->assertSessionHasErrors(['email', 'password']);
        $this->assertDatabaseCount('users', 1);
    }
}

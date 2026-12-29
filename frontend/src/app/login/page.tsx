"use client";

import { useRouter } from "next/navigation";
import { type FormEvent, useEffect } from "react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Field,
  FieldError,
  FieldGroup,
  FieldLabel,
} from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { useCurrentUser, useLogin } from "@/lib/api/auth";

export default function LoginPage() {
  const router = useRouter();
  const { data: user } = useCurrentUser();
  const login = useLogin();

  // Runs after a successful login, and when already signed in.
  useEffect(() => {
    if (user) router.replace("/");
  }, [user, router]);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    login.mutate({
      email: String(form.get("email")),
      password: String(form.get("password")),
    });
  }

  return (
    <main className="flex min-h-svh items-center justify-center p-4">
      <Card className="w-full max-w-sm">
        <CardHeader>
          <CardTitle>
            <h1>Log in to Career Assistant</h1>
          </CardTitle>
          <CardDescription>Stay focused on your career goals.</CardDescription>
        </CardHeader>
        <CardContent>
          {/* method="post" keeps the password out of the URL if the form is
              submitted before JavaScript has loaded. */}
          <form method="post" onSubmit={handleSubmit}>
            <FieldGroup>
              <Field>
                <FieldLabel htmlFor="email">Email</FieldLabel>
                <Input
                  id="email"
                  name="email"
                  type="email"
                  autoComplete="username"
                  required
                />
              </Field>
              <Field>
                <FieldLabel htmlFor="password">Password</FieldLabel>
                <Input
                  id="password"
                  name="password"
                  type="password"
                  autoComplete="current-password"
                  required
                  maxLength={128}
                />
              </Field>
              <FieldError>{login.error?.message}</FieldError>
              <Button type="submit" disabled={login.isPending}>
                {login.isPending ? "Logging in…" : "Log in"}
              </Button>
            </FieldGroup>
          </form>
        </CardContent>
      </Card>
    </main>
  );
}

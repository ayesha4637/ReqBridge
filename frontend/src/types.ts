export type UserRole =
  | "client"
  | "administrator"
  | "business_analyst";

export interface AuthUser {
  id: string;
  full_name: string;
  email: string;
  role: UserRole;
}

export interface LoginResponse {
  access_token: string;
  token_type?: string;
}

export interface Project {
  id?: string;
  _id?: string;
  name: string;
  description: string;
  status?: string;
  [key: string]: any;
}

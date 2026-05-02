import { Link } from "react-router-dom"

export const Logo = () => {
  return (
        <Link to="/">
            <img
              className="max-w-sm"
              src={import.meta.env.BASE_URL + 'gluconext-logo3.png'}
              alt="Logo de GlucoNext"
            />
        </Link>
    )
}
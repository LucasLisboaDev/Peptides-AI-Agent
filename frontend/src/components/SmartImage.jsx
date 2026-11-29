import { useState } from "react";

// An image that can never look broken. A tone-colored gradient sits behind it;
// if the photo fails or has not loaded, the gradient shows and the layout holds.
export default function SmartImage({ image, alt = "", className = "", rounded = true }) {
  const [failed, setFailed] = useState(false);
  const tone = image?.tone || "accent";
  return (
    <div
      className={`smartimg smartimg--${tone}${rounded ? " smartimg--rounded" : ""} ${className}`}
      role="img"
      aria-label={alt}
    >
      {image?.src && !failed ? (
        <img
          src={image.src}
          alt={alt}
          loading="lazy"
          onError={() => setFailed(true)}
          className="smartimg__img"
        />
      ) : null}
    </div>
  );
}

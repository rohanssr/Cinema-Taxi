import React from "react";

interface CinemaTaxiLogoProps {
  className?: string;
  size?: number;
  badge?: boolean;
}

export function CinemaTaxiLogo({
  className = "",
  size = 36,
  badge = true
}: CinemaTaxiLogoProps) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 100 100"
      width={size}
      height={size}
      className={`shrink-0 transition-transform ${className}`}
      aria-label="Cinema Taxi Emblem"
    >
      <defs>
        <linearGradient id="ctLogoBadgeGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#161B26" />
          <stop offset="100%" stopColor="#0B0E14" />
        </linearGradient>
        <linearGradient id="ctLogoYellowGrad" x1="0%" y1="0%" x2="100%" y2="80%">
          <stop offset="0%" stopColor="#FDE047" />
          <stop offset="100%" stopColor="#FACC15" />
        </linearGradient>
        <filter id="ctLogoGlow" x="-20%" y="-20%" width="140%" height="140%">
          <feDropShadow dx="0" dy="1.5" stdDeviation="2.5" floodColor="#FACC15" floodOpacity="0.35" />
        </filter>
      </defs>

      {/* Dark Rounded Badge Background */}
      {badge && (
        <>
          <rect width="100" height="100" rx="22" fill="url(#ctLogoBadgeGrad)" />
          <rect
            x="2"
            y="2"
            width="96"
            height="96"
            rx="20"
            fill="none"
            stroke="#FACC15"
            strokeWidth="1.5"
            strokeOpacity={0.3}
          />
        </>
      )}

      {/* Taxi Cab Roof-Light (Lantern) */}
      <g id="ct-roof-lantern" filter="url(#ctLogoGlow)">
        {/* Mount pedestal */}
        <path d="M45 23 L55 23 L53 26 L47 26 Z" fill="#FACC15" />
        {/* Lantern body */}
        <path d="M37 23 L40 14 C40.5 12.5 42 12 44 12 L56 12 C58 12 59.5 12.5 60 14 L63 23 Z" fill="url(#ctLogoYellowGrad)" />
        {/* Checkered accents on lantern */}
        <rect x="42" y="15.5" width="3.5" height="3" fill="#0B0E14" rx="0.5" />
        <rect x="48.2" y="15.5" width="3.5" height="3" fill="#0B0E14" rx="0.5" />
        <rect x="54.5" y="15.5" width="3.5" height="3" fill="#0B0E14" rx="0.5" />
      </g>

      {/* 35mm Cinema Film Reel */}
      <g id="ct-film-reel" transform="translate(0, 1)">
        {/* Outer Rim */}
        <circle cx="50" cy="56" r="27" fill="none" stroke="#FACC15" strokeWidth="2.5" />
        <circle cx="50" cy="56" r="25" fill="#0B0E14" />
        
        {/* Film Flange Disc Body */}
        <circle cx="50" cy="56" r="23" fill="url(#ctLogoYellowGrad)" />

        {/* Center Hub & Axle */}
        <circle cx="50" cy="56" r="7.5" fill="#0B0E14" />
        <circle cx="50" cy="56" r="3" fill="#FACC15" />

        {/* 4 Symmetrical Reel Apertures */}
        <circle cx="50" cy="41" r="4.2" fill="#0B0E14" />
        <circle cx="50" cy="71" r="4.2" fill="#0B0E14" />
        <circle cx="35" cy="56" r="4.2" fill="#0B0E14" />
        <circle cx="65" cy="56" r="4.2" fill="#0B0E14" />

        {/* 4 Diagonal Accent Pinholes */}
        <circle cx="39.4" cy="45.4" r="2.2" fill="#0B0E14" />
        <circle cx="60.6" cy="45.4" r="2.2" fill="#0B0E14" />
        <circle cx="39.4" cy="66.6" r="2.2" fill="#0B0E14" />
        <circle cx="60.6" cy="66.6" r="2.2" fill="#0B0E14" />
      </g>

      {/* Bottom Taxi Checkered Accent Strip */}
      <g id="ct-checkers" opacity={0.95}>
        {/* Row 1 */}
        <rect x="23" y="87" width="6" height="3" fill="#FACC15" rx="0.6" />
        <rect x="35" y="87" width="6" height="3" fill="#FACC15" rx="0.6" />
        <rect x="47" y="87" width="6" height="3" fill="#FACC15" rx="0.6" />
        <rect x="59" y="87" width="6" height="3" fill="#FACC15" rx="0.6" />
        <rect x="71" y="87" width="6" height="3" fill="#FACC15" rx="0.6" />
        
        {/* Row 2 */}
        <rect x="29" y="90" width="6" height="3" fill="#FACC15" rx="0.6" />
        <rect x="41" y="90" width="6" height="3" fill="#FACC15" rx="0.6" />
        <rect x="53" y="90" width="6" height="3" fill="#FACC15" rx="0.6" />
        <rect x="65" y="90" width="6" height="3" fill="#FACC15" rx="0.6" />
      </g>
    </svg>
  );
}

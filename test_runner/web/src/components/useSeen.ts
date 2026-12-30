import { useEffect, useRef, useState } from "react";

/** Whether people can see an element now, and whether they ever could. */
export function useSeen<E extends Element>() {
  const ref = useRef<E>(null);
  const [isVisible, setIsVisible] = useState(false);
  const [isSeen, setIsSeen] = useState(false);
  useEffect(() => {
    let isOnScreen = false;
    const update = () => {
      const isShown = isOnScreen && !document.hidden;
      setIsVisible(isShown);
      if (isShown) setIsSeen(true);
    };
    const observer = new IntersectionObserver((entries) => {
      isOnScreen = entries.at(-1)?.isIntersecting ?? false;
      update();
    });
    if (ref.current) observer.observe(ref.current);
    document.addEventListener("visibilitychange", update);
    return () => {
      observer.disconnect();
      document.removeEventListener("visibilitychange", update);
    };
  }, []);
  return { ref, isVisible, isSeen };
}

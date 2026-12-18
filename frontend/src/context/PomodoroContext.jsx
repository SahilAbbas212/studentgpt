import { useLocalState } from "../hooks/useLocalState";
import { storageKey } from "../hooks/storage";
import {
    createContext,
    useContext,
    useEffect,
    useState
} from "react";

const PomodoroContext =
createContext();

export const PomodoroProvider =
({ children }) => {

    const [studyMinutes,
    setStudyMinutes] =
    useLocalState("timer_studyMinutes", 25);

    const [breakMinutes,
    setBreakMinutes] =
    useLocalState("timer_breakMinutes", 5);

    const [timeLeft,
    setTimeLeft] =
    useLocalState("timer_timeLeft", 25 * 60);

    const [isRunning,
    setIsRunning] =
    useState(() => Boolean(localStorage.getItem(storageKey("pomodoroEndTime"))));

    const [mode,
    setMode] =
    useLocalState("timer_mode", "Study");

    const [task,
    setTask] =
    useLocalState("timer_task", "");

    const [sessions,
    setSessions] =
    useLocalState("timer_sessions", 0);

    const [focusMinutes, setFocusMinutes] = useLocalState("timer_focusMinutes", 0);

    // ✅ START TIMER

    const startTimer = () => {

        const end =
            Date.now() +
            timeLeft * 1000;



        localStorage.setItem(
            storageKey("pomodoroEndTime"),
            end
        );

        setIsRunning(true);
    };

    // ✅ PAUSE TIMER

    const pauseTimer = () => {

        setIsRunning(false);

        localStorage.removeItem(
            storageKey("pomodoroEndTime")
        );
    };

    // ✅ RESET TIMER

    const resetTimer = () => {

        setIsRunning(false);

        localStorage.removeItem(
            storageKey("pomodoroEndTime")
        );

        setMode("Study");

        setTimeLeft(
            studyMinutes * 60
        );
    };

    // ✅ GLOBAL TIMER

    useEffect(() => {

        if (!isRunning) return;
        const interval =
            setInterval(() => {

                const savedEndTime =
                    localStorage.getItem(
                        storageKey("pomodoroEndTime")
                    );

                if (
                    savedEndTime &&
                    isRunning
                ) {

                    const remaining =
                        Math.ceil(
                            (
                                savedEndTime -
                                Date.now()
                            ) / 1000
                        );

                    if (
                        remaining <= 0
                    ) {

                        // ✅ BELL

                        const audio =
                            new Audio(
                                "/bell.mp3"
                            );

                        audio.play().catch(() => {});

                        if (
                            mode === "Study"
                        ) {

                            setFocusMinutes(prev => prev + studyMinutes);
                            setSessions(
                                prev => prev + 1
                            );

                            setMode("Break");

                            setTimeLeft(
                                breakMinutes * 60
                            );

                        } else {

                            setMode("Study");

                            setTimeLeft(
                                studyMinutes * 60
                            );
                        }

                        localStorage.removeItem(
                            storageKey("pomodoroEndTime")
                        );

                        setIsRunning(false);

                    } else {

                        setTimeLeft(
                            remaining
                        );
                    }
                }

            }, 1000);

        return () =>
            clearInterval(interval);

    }, [
        isRunning,
        mode,
        studyMinutes,
        breakMinutes
    ]);

    return (

        <PomodoroContext.Provider
            value={{

                studyMinutes,
                setStudyMinutes,

                breakMinutes,
                setBreakMinutes,

                timeLeft,
                setTimeLeft,

                isRunning,
                setIsRunning,

                mode,
                setMode,

                task,
                setTask,

                sessions, focusMinutes,

                startTimer,
                pauseTimer,
                resetTimer

            }}
        >

            {children}

        </PomodoroContext.Provider>
    );
};

export const usePomodoro =
() => useContext(PomodoroContext);
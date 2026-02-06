import { useEffect, useState } from "react";
import * as signalR from "@microsoft/signalr";
import { useSelector } from "react-redux";
import { RootState } from "../redux/store";
import { Notification } from "../types/notification";
import { notificationService } from "../services/notificationService";

export const useNotifications = () => {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const { user } = useSelector((state: RootState) => state.auth);
  const employeeId = user?.employeeId;

  useEffect(() => {
    if (!employeeId) return;

    const fetchNotifications = async () => {
      const data = await notificationService.getNotifications(employeeId);
      setNotifications(data);
    };

    fetchNotifications();

    const hubConnection = new signalR.HubConnectionBuilder()
      .withUrl(`${import.meta.env.VITE_API_SIGNALR_HUB_URL}?employeeId=${employeeId}`, {
        withCredentials: false,
      })
      .withAutomaticReconnect()
      .build();

    hubConnection.on("ReceiveNotification", (notification: Notification) => {
      setNotifications((prev) => [notification, ...prev]);
    });

    hubConnection.start();

    return () => {
      hubConnection.stop();
    };
  }, [employeeId]);

  return { notifications };
};

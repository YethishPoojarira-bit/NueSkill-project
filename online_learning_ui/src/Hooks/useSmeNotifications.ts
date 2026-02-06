import { useEffect, useState } from "react";
import * as signalR from "@microsoft/signalr";
import { useSelector } from "react-redux";
import { RootState } from "../redux/store";
import { Notification } from "../types/notification";
import { notificationService } from "../services/notificationService";
import { ROLES } from "../constants/roles";

export const useSmeNotifications = () => {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const { user } = useSelector((state: RootState) => state.auth);
  const employeeId = user?.employeeId;
  const userRole = user?.role?.toLowerCase();

  useEffect(() => {
    if (!employeeId || !userRole) return;
    if (userRole !== ROLES.SME) return;

    const fetchNotifications = async () => {
        const data = await notificationService.getNotifications(employeeId);
        setNotifications(data);
      };

    fetchNotifications();
    
    const smeHub = new signalR.HubConnectionBuilder()
      .withUrl(
        `${import.meta.env.VITE_API_SME_SIGNALR_HUB_URL}?employeeId=${employeeId}`,
        { withCredentials: false }
      )
      .withAutomaticReconnect()
      .build();

    smeHub.on("ReceiveSmeNotification", (notification: Notification) => {
      setNotifications((prev) => [notification, ...prev]);
    });

    smeHub.start().catch(() => {});

    return () => {
      smeHub.stop().catch(() => {});
    };
  }, [employeeId, userRole]);

  return { notifications };
};
